"""Help with much or long footage: line up cameras and recorders, light copies to cut with, and splitting without loss."""

import argparse
import array
import cmath
import json
import os
import re
from pathlib import Path

from .catalog import fingerprint
from .core import VIDEO_EXT, StudioError, clock, encode, ffmpeg, probe, run, find_tool, say, temp_output, write_json, write_text

FINE = 1000  # steps a second of the loudness curve
ROUGH = 20


def curve(path):
    """How loud the voice range is, a thousand times a second."""
    raw = ffmpeg("-loglevel", "error", "-i", path, "-map", "0:a:0", "-af", f"aresample=8000,pan=mono|c0=c0,highpass=f=200,aeval=abs(val(0)),lowpass=f=300,aresample={FINE}",
                 "-ac", "1", "-f", "s16le", "-", binary=True).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[:len(raw) // 2 * 2])
    return pcm


def rises(level, step):
    """Where it gets louder, in coarser steps. Rises line up better than levels between different microphones."""
    rough = [sum(level[i:i + step]) for i in range(0, len(level) - step + 1, step)]
    up = [max(0, b - a) for a, b in zip(rough, rough[1:])]
    top = sorted(up)[int(len(up) * 0.98)] if up else 0
    up = [min(x, top) for x in up]  # one slammed door must not decide
    mean = sum(up) / max(1, len(up))
    return [x - mean for x in up]


def fft(x):
    n = len(x)
    if n == 1:
        return x
    even, odd = fft(x[0::2]), fft(x[1::2])
    turn = [cmath.exp(-2j * cmath.pi * k / n) * odd[k] for k in range(n // 2)]
    return [e + t for e, t in zip(even, turn)] + [e - t for e, t in zip(even, turn)]


def rough_offset(a, b):
    """Shift of b against a in rough steps, and how far the best match stands above the next one."""
    n = 1
    while n < len(a) + len(b):
        n *= 2
    fa, fb = fft([*a, *[0.0] * (n - len(a))]), fft([*b, *[0.0] * (n - len(b))])
    # The inverse transform, written as a forward one of the conjugate.
    match = [v.real for v in fft([(x.conjugate() * y).conjugate() for x, y in zip(fa, fb)])]
    best = max(range(n), key=match.__getitem__)
    near = {(best + k) % n for k in range(-ROUGH, ROUGH + 1)}
    second = max((v for i, v in enumerate(match) if i not in near), default=0) or 1e-9
    return (best if best < n // 2 else best - n), match[best] / max(second, 1e-9)


def fine_offset(a, b, guess, middle, reach=120, long=8000):
    """The same to a thousandth of a second, around one place in a."""
    start = max(0, int(middle) - long // 2, -guess + reach)
    end = min(len(a), start + long, len(b) - guess - reach)
    if end - start < FINE:
        return None
    x = a[start:end:2]
    mx = sum(x) / len(x)
    x = [v - mx for v in x]
    if sum(v * v for v in x) < len(x):
        return None
    best = None
    for lag in range(guess - reach, guess + reach + 1):
        y = b[start + lag:end + lag:2]
        my = sum(y) / len(y)
        score = sum(p * (q - my) for p, q in zip(x, y)) / (sum((q - my) ** 2 for q in y) or 1) ** 0.5
        if best is None or score > best[0]:
            best = (score, lag)
    return best[1], best[0] / sum(v * v for v in x) ** 0.5


def compare(a, b):
    """offset and rate, so that time in b = offset + time in a x rate; and how sure it is."""
    step = FINE // ROUGH
    steps, sure = rough_offset(rises(a, step), rises(b, step))
    guess = steps * step
    begin, end = max(0, -guess), min(len(a), len(b) - guess)
    if end - begin < 2 * FINE:
        return guess / FINE, 1.0, 0.0
    places = [begin + (end - begin) * p for p in (0.1, 0.5, 0.9)]
    found = [(p, fine_offset(a, b, guess, p)) for p in places]
    found = [(p, *f) for p, f in found if f is not None and abs(f[0] - guess) < 115]
    if not found:
        return guess / FINE, 1.0, 0.0
    rate = 1.0
    if len(found) > 1 and end - begin > 300 * FINE:  # drift can only be seen over minutes
        (p, x, _), (q, y, _) = found[0], found[-1]
        rate = 1 + (y - x) / (q - p)
    lags = sorted(lag - (rate - 1) * p for p, lag, _ in found)
    alike = sorted(score for _, _, score in found)[len(found) // 2]
    # Two separate signs: places far apart give the same answer, and the two curves really look alike there.
    agree = len(found) > 1 and lags[-1] - lags[0] <= 20 and alike > 0.3
    return lags[len(lags) // 2] / FINE, rate, max(sure, 2.0 if agree else 0)


def sync(argv):
    a = argparse.ArgumentParser(prog="studio.py sync", description="Line up cameras and separate recorders by their sound, and write a cut list on one shared clock.")
    a.add_argument("files", nargs="+", help="the one that ran the whole time first")
    a.add_argument("-o", "--out", required=True, help="cut list to write (.json)")
    a.add_argument("--sound", help="file whose sound the film uses (default: the first file)")
    o = a.parse_args(argv)
    if len(o.files) < 2:
        raise StudioError("Give at least two files.")
    out, names, sources, bad = Path(o.out), {}, {}, 0
    for f in o.files:
        if not probe(f)["audio"]:
            raise StudioError(f"{f} has no sound, so it cannot be lined up. Use a clap, or something both show, and write `offset` by hand.")
        name = re.sub(r"[^a-z0-9]+", "-", Path(f).stem.lower()).strip("-") or "file"
        while name in sources:
            name += "-2"
        names[f] = name
        sources[name] = {"file": Path(os.path.relpath(Path(f).resolve(), out.resolve().parent)).as_posix(), "offset": 0}
    if o.sound and o.sound not in names:
        raise StudioError("--sound must be one of the files.")
    first = curve(o.files[0])
    for f in o.files[1:]:
        offset, rate, sure = compare(first, curve(f))
        s = sources[names[f]]
        s["offset"] = round(offset, 3)
        if abs(rate - 1) > 2e-6:
            s["rate"] = round(rate, 8)
        good = sure >= 1.3
        bad += not good
        say(f"{f}: second {max(0, -offset):.3f} of the first file is second {max(0, offset):.3f} here"
            + (f", drifts {abs(rate - 1) * 3600:.2f} s an hour" if abs(rate - 1) > 2e-6 else "") + ("" if good else ". NOT SURE: check it by eye"))
    info = [probe(f) for f in o.files]
    begin = max(0.0, *[-sources[names[f]]["offset"] for f in o.files])
    end = min((i["duration"] - sources[names[f]]["offset"]) / sources[names[f]].get("rate", 1) for f, i in zip(o.files, info))
    pictures = [names[f] for f, i in zip(o.files, info) if i["video"]]
    data = {"sources": sources, "sound": names[o.sound or o.files[0]]}
    if pictures and end > begin:
        data["clips"] = [{"source": pictures[0], "in": round(begin + 0.01, 2), "out": round(end - 0.01, 2)}]
    write_json(out, data)
    say(f"{out}: {len(sources)} sources, all running from {clock(begin)} to {clock(max(end, 0))} of the first file.")
    return 1 if bad else 0


def proxy(argv):
    a = argparse.ArgumentParser(prog="studio.py proxy", description="Make small copies of heavy footage to cut with. `assemble --proxies` uses them; the final version uses the originals.")
    a.add_argument("folder")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--height", type=int, default=540)
    o = a.parse_args(argv)
    folder, out = Path(o.folder), Path(o.out)
    files = sorted(p for p in folder.rglob("*") if p.suffix.lower() in VIDEO_EXT and out.resolve() not in p.resolve().parents)
    if not files:
        raise StudioError(f"No video in {folder}.")
    out.mkdir(parents=True, exist_ok=True)
    index, made = {}, 0
    for f in files:
        name = f"{f.stem}-{fingerprint(f)[:8]}-{o.height}.mp4"
        if not (out / name).exists():
            part = temp_output(out / name)
            encode("-i", f, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"scale=-2:{o.height}", "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", "veryfast",
                   "-crf", "26", "-g", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", part)
            part.replace(out / name)
            made += 1
            say(f"  {name}")
        index[str(f.resolve())] = name
        write_json(out / "proxies.json", index)
    say(f"{len(files)} small copies in {out}, {made} new.")


def split(argv):
    a = argparse.ArgumentParser(prog="studio.py split", description="Split a long file without encoding it again. Parts begin at the nearest key picture before each time.")
    a.add_argument("file")
    a.add_argument("-o", "--out", required=True, help="folder")
    how = a.add_mutually_exclusive_group(required=True)
    how.add_argument("--every", type=float, help="seconds a part")
    how.add_argument("--at", type=float, nargs="+", help="times in seconds")
    how.add_argument("--max-mb", type=float, help="keep each part under about this size")
    o = a.parse_args(argv)
    info, out = probe(o.file), Path(o.out)
    every = o.every
    if o.max_mb:
        every = info["duration"] * (o.max_mb * 0.9e6) / info["bytes"]
        if every < 2:
            raise StudioError("The parts would be under two seconds. Allow more, or make the file smaller first.")
    out.mkdir(parents=True, exist_ok=True)
    source = Path(o.file)
    cut = ["-segment_times", ",".join(map(str, sorted(o.at)))] if o.at else ["-segment_time", f"{every:.3f}"]
    encode("-i", source, "-map", "0:v?", "-map", "0:a?", "-c", "copy", "-f", "segment", *cut, "-reset_timestamps", "1", out / f"{source.stem}-%03d{source.suffix}")
    for p in sorted(out.glob(f"{source.stem}-[0-9][0-9][0-9]{source.suffix}")):
        say(f"{p}: {clock(probe(p)['duration'])}, {p.stat().st_size / 1e6:.1f} MB")


def read_chapters(path):
    rows = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        m = re.match(r"^\s*(?:(\d+):)?(\d{1,2}):(\d{2})\s+[-–—]?\s*(.+?)\s*$", line)
        if not m:
            raise StudioError(f"{path}, line {n}: write the time and the title, as in 12:05 Why it matters")
        rows.append((int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3]), m[4]))
    return rows


def chapters(argv):
    a = argparse.ArgumentParser(prog="studio.py chapters", description="Check a chapter list, put it into the file, and print it for the description.")
    a.add_argument("file")
    a.add_argument("list", help="a text file with one line a chapter: 12:05 Why it matters")
    a.add_argument("-o", "--out", help="write a copy of the film with the chapters inside")
    o = a.parse_args(argv)
    rows, total = read_chapters(o.list), probe(o.file)["duration"]
    faults = []
    if not rows or rows[0][0] != 0:
        faults.append("the first chapter must begin at 0:00")
    if len(rows) < 3:
        faults.append("YouTube wants at least three")
    for (t, title), (u, _) in zip(rows, [*rows[1:], (total, "")]):
        if u - t < 10:
            faults.append(f"'{title}' is {u - t:.0f} s long; YouTube wants ten or more, in rising order")
    long = total >= 3600
    for t, title in rows:
        say(f"{int(t // 3600)}:{int(t // 60 % 60):02}:{int(t % 60):02} {title}" if long else f"{int(t // 60)}:{int(t % 60):02} {title}")
    if faults:
        raise StudioError("; ".join(faults) + ".")
    if o.out:
        out = Path(o.out)
        text = [";FFMETADATA1"]
        for (t, title), (u, _) in zip(rows, [*rows[1:], (total, "")]):
            clean = re.sub(r"([=;#\\])", r"\\\1", title)
            text += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(t * 1000)}", f"END={int(u * 1000)}", f"title={clean}"]
        note = temp_output(out).with_suffix(".txt")
        write_text(note, "\n".join(text) + "\n")
        part = temp_output(out)
        try:
            encode("-i", o.file, "-i", note, "-map", "0:v?", "-map", "0:a?", "-map_metadata", "0", "-map_chapters", "1", "-c", "copy", "-movflags", "+faststart", part)
        finally:
            note.unlink(missing_ok=True)
        part.replace(out)
        data = json.loads(run([find_tool("ffprobe", True), "-v", "error", "-show_chapters", "-of", "json", out]).stdout)
        say(f"{out}: {len(data['chapters'])} chapters inside")


def main(name, argv):
    return {"sync": sync, "proxy": proxy, "split": split, "chapters": chapters}[name](argv)
