"""Measures a sample video. The numbers say where to look; the pictures are what to look at."""

import argparse
import array
import re
from pathlib import Path

from .core import StudioError, clock, ffmpeg, loudness, probe, say, write_json, write_text
from .pixels import contact_sheet, frame_strip, palette


def window(o):
    args = []
    if o.start:
        args += ["-ss", str(o.start)]
    if o.seconds:
        args += ["-t", str(o.seconds)]
    return args


def frame_facts(path, args):
    """One row a frame: time, change from the frame before, cut score, brightness, saturation, hue."""
    text = ffmpeg("-loglevel", "error", *args, "-i", path, "-map", "0:v:0", "-vf",
                  "scale=320:-2,scdet=threshold=100,signalstats,metadata=print:file=-", "-fps_mode", "passthrough",
                  "-f", "null", "-").stdout
    rows, row = [], None
    keys = {"lavfi.scd.mafd": "move", "lavfi.scd.score": "cut", "lavfi.signalstats.YAVG": "light",
            "lavfi.signalstats.SATAVG": "colour", "lavfi.signalstats.HUEMED": "hue"}
    for line in text.splitlines():
        if line.startswith("frame:"):
            m = re.search(r"pts_time:([\d.]+)", line)
            row = {"t": float(m.group(1)) if m else 0, "move": 0, "cut": 0, "light": 0, "colour": 0, "hue": 0}
            rows.append(row)
        elif row is not None and "=" in line:
            k, v = line.split("=", 1)
            if k in keys:
                row[keys[k]] = float(v)
    if not rows:
        raise StudioError(f"No frames could be read from {path}.")
    first = rows[0]["t"]
    for r in rows:
        r["t"] -= first
    return rows


def find_cuts(rows, threshold):
    """Frames that differ from the one before far more than their neighbours do."""
    cuts = []
    for i in range(1, len(rows)):
        if rows[i]["cut"] < threshold:
            continue
        near = [rows[j]["move"] for j in range(max(1, i - 4), min(len(rows), i + 5)) if j != i]
        if rows[i]["move"] > 2 * (sum(near) / len(near) if near else 0) and (not cuts or i - cuts[-1] > 2):
            cuts.append(i)
    return cuts


def find_landings(rows, cuts, fps, limit=8):
    """Moments where a fast move stops: the places that show how things arrive on screen."""
    span = max(2, round(fps * 0.2))
    near_cut = {j for c in cuts for j in range(c - 1, c + 2)}
    found = []
    for i in range(span, len(rows) - span):
        before = [rows[j]["move"] for j in range(i - span, i) if j not in near_cut]
        after = [rows[j]["move"] for j in range(i, i + span) if j not in near_cut]
        if before and after and max(before) > 1.0:
            drop = max(before) - 3 * (sum(after) / len(after)) - before[-1] * 0.2
            if drop > 0.5:
                found.append((drop, i))
    picked = []
    for _, i in sorted(found, reverse=True):
        if all(abs(i - p) > fps * 0.6 for p in picked):
            picked.append(i)
        if len(picked) == limit:
            break
    return sorted(picked)


def onsets(path, args, rate=8000, hop=80):
    """How much louder each hundredth of a second is than the last, in the low and high notes together."""
    total = None
    for band in ("lowpass=f=160", "highpass=f=1800"):
        raw = ffmpeg("-loglevel", "error", *args, "-i", path, "-map", "0:a:0", "-af", f"{band},aresample={rate}", "-ac", "1",
                     "-f", "s16le", "-", binary=True).stdout
        pcm = array.array("h")
        pcm.frombytes(raw[:len(raw) // 2 * 2])
        level = [sum(abs(x) for x in pcm[i:i + hop]) / hop for i in range(0, len(pcm) - hop + 1, hop)]
        flux = [0.0] + [max(0.0, b - a) for a, b in zip(level, level[1:])]
        top = max(flux, default=0) or 1
        flux = [x / top for x in flux]
        total = flux if total is None else [a + b for a, b in zip(total, flux)]
    return total or []


def tempo(flux, hops=100):
    """(bpm, first beat in seconds, how sure from 0 to 1), or None where there is no steady beat."""
    n = len(flux)
    if n < hops * 4:
        return None
    mean = sum(flux) / n
    x = [f - mean for f in flux]
    power = sum(v * v for v in x)
    if power < 1e-6 * n:  # nothing rises or falls
        return None

    def match(lag):
        return sum(a * b for a, b in zip(x, x[lag:])) / power * n / (n - lag)

    scores = {lag: match(lag) for lag in range(int(hops * 60 / 200), int(hops * 60 / 60) + 1)}
    def full(lag):
        return scores[lag] + 0.5 * match(2 * lag) if 2 * lag < n // 2 else scores[lag]
    # Halves and doubles match as well; a beat near 120 is the likeliest reading.
    best = max(scores, key=lambda lag: full(lag) * (1 - min(abs(60 * hops / lag - 120) / 240, 0.5)))
    if scores[best] < 0.12:
        return None
    # A finer reading from a peak many beats later.
    lag, times = float(best), 1
    while lag * times * 2 < n / 2 and times < 32:
        times *= 2
        centre = round(lag * times)
        lag = max(range(centre - times // 2 - 1, centre + times // 2 + 2), key=match) / times
    phase = max((p / 2 for p in range(int(lag * 2))), key=lambda p: sum(flux[int(p + k * lag)] for k in range(int((n - p - 1) / lag))))
    return round(60 * hops / lag, 1), round(phase / hops, 2), round(min(scores[best], 1), 2)


def shots_of(rows, cuts, path, start):
    edges = [0, *cuts, len(rows)]
    step = rows[1]["t"] - rows[0]["t"] if len(rows) > 1 else 0
    shots = []
    for n, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        part = rows[a:b]
        moves = [r["move"] for r in part[1:]] or [0]
        end = rows[b]["t"] if b < len(rows) else rows[-1]["t"] + step
        shots.append({
            "shot": n, "start": round(part[0]["t"] + start, 3), "end": round(end + start, 3), "seconds": round(end - part[0]["t"], 2),
            "frames": b - a, "movement": round(sum(moves) / len(moves), 2), "peak": round(max(moves), 2),
            "brightness": round(sum(r["light"] for r in part) / len(part)), "saturation": round(sum(r["colour"] for r in part) / len(part)),
            "colours": palette(path, start + (part[0]["t"] + end) / 2) if n <= 60 else [],
        })
    return shots


def shares_on_beat(cuts, rows, beat):
    if not beat or not cuts:
        return None
    bpm, first, _ = beat
    gap = 60 / bpm
    off = [abs((rows[c]["t"] - first + gap / 2) % gap - gap / 2) for c in cuts]
    return round(sum(o <= 0.05 for o in off) / len(off), 2)


def study(argv):
    a = argparse.ArgumentParser(prog="studio.py study", description="Measure a sample video and make the pictures to look at.")
    a.add_argument("file")
    a.add_argument("-o", "--out", help="folder for the result (default: studies/NAME beside the file)")
    a.add_argument("--start", type=float, default=0, help="seconds")
    a.add_argument("--seconds", type=float, help="study only this much; for long films")
    a.add_argument("--threshold", type=float, default=8, help="how different two frames must be to count as a cut (0-100, default 8)")
    o = a.parse_args(argv)
    path = Path(o.file)
    info = probe(path)
    if not info["video"]:
        raise StudioError(f"{path} has no picture. For sound alone use `studio.py check` or `mix`.")
    out = Path(o.out) if o.out else path.parent / "studies" / path.stem
    args = window(o)
    fps = info["video"]["fps"]
    rows = frame_facts(path, args)
    cuts = find_cuts(rows, o.threshold)
    beat = tempo(onsets(path, args)) if info["audio"] else None
    loud = loudness(path) if info["audio"] else None
    shots = shots_of(rows, cuts, path, o.start)
    landings = find_landings(rows, cuts, fps)
    still = sum(r["move"] < 0.15 for r in rows[1:]) / max(1, len(rows) - 1)
    length = shots[-1]["end"] - o.start

    middle = [(s["start"] + s["end"]) / 2 for s in shots]
    if len(middle) < 12:  # few cuts: a look at regular steps says more
        middle = [o.start + length * (i + 0.5) / 20 for i in range(20)]
    pages = [middle[i:i + 30] for i in range(0, min(len(middle), 120), 30)]
    for n, times in enumerate(pages, 1):
        contact_sheet(path, times, out / f"overview-{n}.jpg", cols=5, width=1800)
    first = round(o.start * fps)
    strips = []
    for kind, places in (("cut", cuts[:6]), ("landing", landings)):
        for i in places:
            name = f"{kind}-{clock(rows[i]['t'] + o.start).replace(':', 'm').replace('.', 's')}.jpg"
            frame_strip(path, max(0, first + i - (4 if kind == "cut" else round(fps * 0.2))), 12, out / name)
            strips.append(name)

    data = {"file": path.name, "media": info, "start": o.start, "seconds": round(length, 2), "cuts": len(cuts),
            "average_shot": round(length / len(shots), 2), "tempo": beat and dict(zip(("bpm", "first_beat", "sure"), beat)),
            "cuts_on_beat": shares_on_beat(cuts, rows, beat), "loudness": loud, "still_share": round(still, 2),
            "shots": shots, "landings": [round(rows[i]["t"] + o.start, 3) for i in landings], "pictures": strips}
    write_json(out / "study.json", data)
    write_text(out / "study.md", report(data, len(pages)))
    say(f"{len(shots)} shots in {length:.1f} s, average {data['average_shot']} s" + (f", about {beat[0]:g} bpm" if beat else ""))
    say(f"Read {out / 'study.md'}, then look at every picture beside it.")


def report(d, pages):
    v, a = d["media"]["video"], d["media"]["audio"]
    t, loud = d["tempo"], d["loudness"]
    lines = [f"# Study of {d['file']}", "", "Measured by `studio.py study`. The last part is for what only looking can tell.", "",
             "## Facts", "",
             f"- Picture: {v['width']}x{v['height']}, {v['fps']:g} fps, {v['codec']}, {v['pixels']}, colour {v['matrix'] or 'not tagged'}",
             f"- Sound: {a['codec']}, {a['rate']} Hz, {a['channels']} channels" if a else "- Sound: none",
             f"- Length studied: {d['seconds']} s, {len(d['shots'])} shots, {d['average_shot']} s each on average",
             f"- Nothing moves in {d['still_share']:.0%} of the frames"]
    if t:
        lines.append(f"- Tempo: about {t['bpm']:g} bpm, first beat near {t['first_beat']} s (sureness {t['sure']}; it can be half or double)")
        if d["cuts_on_beat"] is not None:
            lines.append(f"- {d['cuts_on_beat']:.0%} of the cuts are within 0.05 s of a beat")
    elif a:
        lines.append("- Tempo: no steady beat found")
    if loud and loud["lufs"] is not None:
        lines.append(f"- Loudness: {loud['lufs']} LUFS, range {loud['range']} LU, true peak {loud['true_peak']} dBTP")
    lines += ["", "Only hard cuts are counted. Dissolves, wipes and one thing turning into the next do not show up as cuts: "
              "a long shot with high movement often hides some.", "", "## Shots", "",
              "| Shot | Starts | Length | Frames | Movement | Peak | Light | Colours |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for s in d["shots"]:
        lines.append(f"| {s['shot']} | {clock(s['start'])} | {s['seconds']} | {s['frames']} | {s['movement']} | {s['peak']} | "
                     f"{s['brightness']} | {' '.join(c for c, _ in s['colours'][:4])} |")
    lines += ["", "## Pictures", "", *[f"- [overview-{n}.jpg](overview-{n}.jpg)" for n in range(1, pages + 1)],
              *[f"- [{p}]({p})" for p in d["pictures"]], "", "## What the pictures show", "",
              "Fill this in from the pictures. Give the time of every claim.", "",
              "| Question | Answer, with times |", "| --- | --- |",
              "| What happens in the first two seconds? |  |", "| How does each scene become the next? |  |",
              "| How do things land: blur, overshoot, squash, settle, how many frames? |  |",
              "| Type: faces, weights, sizes, how words come and go |  |", "| Colour: what is the world, and where does it change? |  |",
              "| Camera: still, drift, push, orbit? |  |", "| Materials, light and depth |  |",
              "| Sound: what is hit, what is left silent? (a person must listen) |  |", "| How does it end, and how long does the end hold? |  |",
              "| Which three things are worth learning? |  |", "| What must not be copied? |  |", ""]
    return "\n".join(lines)


def sheet(argv):
    a = argparse.ArgumentParser(prog="studio.py sheet", description="One picture of many moments of a video, each with its time.")
    a.add_argument("file")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--count", type=int, default=20)
    a.add_argument("--every", type=float, help="seconds between pictures, instead of --count")
    a.add_argument("--at", type=float, nargs="+", help="exact seconds")
    a.add_argument("--start", type=float, default=0)
    a.add_argument("--end", type=float)
    a.add_argument("--cols", type=int, default=5)
    a.add_argument("--width", type=int, default=1800)
    o = a.parse_args(argv)
    end = o.end or probe(o.file)["duration"] or 0
    if o.at:
        times = o.at
    elif o.every:
        times = [o.start + i * o.every for i in range(int((end - o.start) / o.every) + 1)]
    else:
        times = [o.start + (end - o.start) * (i + 0.5) / o.count for i in range(o.count)]
    times = [t for t in times if t <= end]
    if not times or len(times) > 120:
        raise StudioError(f"{len(times)} pictures. Ask for 1 to 120.")
    contact_sheet(o.file, times, o.out, o.cols, o.width)
    say(f"{len(times)} moments in {o.out}")


def strip(argv):
    a = argparse.ArgumentParser(prog="studio.py strip", description="Consecutive frames around one moment, to see how something moves.")
    a.add_argument("file")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--at", type=float, required=True, help="seconds; the strip starts here")
    a.add_argument("--count", type=int, default=12)
    a.add_argument("--cols", type=int, default=6)
    o = a.parse_args(argv)
    fps = (probe(o.file)["video"] or {}).get("fps") or 0
    n = frame_strip(o.file, round(o.at * fps), min(o.count, 60), o.out, o.cols)
    say(f"{n} frames in {o.out}")


def main(name, argv):
    return {"study": study, "sheet": sheet, "strip": strip}[name](argv)
