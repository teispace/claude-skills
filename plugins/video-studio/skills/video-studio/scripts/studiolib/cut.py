"""Cutting footage from a list. The list is a small JSON file a person can read and change:

    {"fps": 30, "width": 1080, "height": 1920, "clips": [
      {"file": "talk.mp4", "in": 1.20, "out": 4.85, "x": 0.4, "note": "best take"}]}

Seconds are counted in the source file. timeline.py works out which frame of which file is on screen;
this file makes the pieces and joins them.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import time
from fractions import Fraction
from pathlib import Path

from .captions import read_words
from .core import StudioError, clock, encode, ffmpeg, ffmpeg_list, probe, read_json, say, temp_output, write_json, write_text
from .render import COLOUR, TO_709, fit_filter
from .timeline import Plan, rate_of, rate_text


def silences(path, level, shortest):
    text = ffmpeg("-i", path, "-map", "0:a:0", "-af", f"silencedetect=n={level}dB:d={shortest}", "-f", "null", "-").stderr
    starts = [max(0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", text)]
    return list(zip(starts, ends + [float("inf")] * (len(starts) - len(ends))))


def keep_parts(quiet, total, pad, shortest):
    """What is left between the pauses, with a little air on both sides."""
    parts, at = [], 0.0
    for a, b in [*quiet, (total, total)]:
        if a > at:
            parts.append([max(0, at - pad), min(total, a + pad)])
        at = max(at, min(b, total))
    joined = []
    for p in parts:
        if joined and p[0] <= joined[-1][1]:
            joined[-1][1] = p[1]
        else:
            joined.append(p)
    return [p for p in joined if p[1] - p[0] >= shortest]


def without(parts, begin, end, shortest):
    """The parts with one stretch taken out."""
    left = []
    for a, b in parts:
        if end <= a or begin >= b:
            left.append([a, b])
        else:
            left += [[x, y] for x, y in ((a, begin), (end, b)) if y - x >= shortest]
    return left


def pauses(argv):
    a = argparse.ArgumentParser(prog="studio.py pauses", description="Find the pauses in speech and write a cut list without them. "
                                "Nothing is cut until `assemble` runs, so look the list over first.")
    a.add_argument("file")
    a.add_argument("-o", "--out", required=True, help="cut list to write (.json)")
    a.add_argument("--level", type=float, help="quieter than this is a pause, in dB (default: 16 under the average level)")
    a.add_argument("--pause", type=float, default=0.6, help="shortest pause to take out, in seconds (default 0.6)")
    a.add_argument("--pad", type=float, default=0.12, help="air kept around speech, in seconds (default 0.12)")
    a.add_argument("--shortest", type=float, default=0.25, help="drop pieces shorter than this (default 0.25)")
    a.add_argument("--words", help="transcript with word times (.json), to take out single words as well")
    a.add_argument("--drop", default="", help="words to take out, with commas between: um,uh,erm. Needs --words")
    o = a.parse_args(argv)
    if o.drop and not o.words:
        raise StudioError("--drop needs the transcript: --words FILE.json")
    info = probe(o.file)
    if not info["audio"]:
        raise StudioError(f"{o.file} has no sound.")
    level = o.level
    if level is None:
        text = ffmpeg("-i", o.file, "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-").stderr
        m = re.search(r"mean_volume: (-?[\d.]+) dB", text)
        level = max(-60.0, float(m.group(1)) - 16) if m else -45.0
    parts = keep_parts(silences(o.file, level, o.pause), info["duration"], o.pad, o.shortest)
    if not parts:
        raise StudioError(f"Everything is under {level:.0f} dB. Try a lower --level.")
    dropped = 0
    if o.drop:
        unwanted = {w.strip().casefold() for w in o.drop.split(",") if w.strip()}
        for w in read_words(read_json(o.words)):
            if re.sub(r"[^\w'-]", "", w["word"]).casefold() in unwanted:
                parts = without(parts, w["start"] - 0.03, w["end"] + 0.03, o.shortest)
                dropped += 1
    out = Path(o.out)
    data = {"clips": [{"file": beside(o.file, out), "in": round(x, 3), "out": round(y, 3)} for x, y in parts]}
    if info["video"]:
        v = info["video"]
        data = {"fps": rate_text(rate_of(v["rate"] if v["fps"] else 30)) if v["constant_rate"] else round(v["fps"]) or 30, "width": v["width"] // 2 * 2, "height": v["height"] // 2 * 2, **data}
    write_json(out, data)
    kept = sum(y - x for x, y in parts)
    if o.drop:
        say(f"{dropped} words taken out. Listen to each join: a word cut out of a sentence can take a breath with it.")
    say(f"{len(parts)} pieces, {kept:.1f} s of {info['duration']:.1f} s kept, pauses under {level:.0f} dB. Cut list: {out}")


def beside(path, cut_list):
    """The path from the cut list's folder, so the project can move. Another Windows drive has no such path."""
    try:
        return Path(os.path.relpath(Path(path).resolve(), cut_list.resolve().parent)).as_posix()
    except ValueError:
        return str(Path(path).resolve())


TONE_MAP = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv"
CODECS = {
    "h264": (".mov", "yuv420p", ["-c:v", "libx264", "-preset", "fast", "-bf", "0"]),
    "prores": (".mov", "yuv422p10le", ["-c:v", "prores_ks", "-profile:v", "3", "-vendor", "apl0"]),
}


def number(x):
    return f"{float(x):.6f}"


def moving(c, first, size):
    """A slow move over a clip or picture: `move` holds [x, y, zoom] at its start and at its end."""
    a, b = ([float(v) for v in c["move"][k]] for k in ("from", "to"))
    if min(a[2], b[2]) < 1:
        raise StudioError(f"{c['name']}: zoom in `move` starts at 1, the whole picture.")
    p = f"min(1,(on+{first})/{max(1, c['frames'] - 1)})"
    p = f"({p}*{p}*(3-2*{p}))"
    zoom = f"({a[2]}+{b[2] - a[2]}*{p})"
    left = f"(W-W/{zoom})*({a[0]}+{b[0] - a[0]}*{p})"
    top = f"(H-H/{zoom})*({a[1]}+{b[1] - a[1]}*{p})"
    right, low = f"{left}+W/{zoom}", f"{top}+H/{zoom}"
    corners = [(left, top), (right, top), (left, low), (right, low)]
    points = ":".join(f"x{i}='{x}':y{i}='{y}'" for i, (x, y) in enumerate(corners))
    return f"perspective={points}:sense=source:interpolation=cubic:eval=frame"


def picture(plan, c, first, count, n, size, proxies, over=False):
    """The input and the filters that give `count` frames of a clip, starting at its frame `first`."""
    fps = rate_text(plan.fps)
    long = number(count / plan.fps)
    if c["path"] is None:
        args = ["-f", "lavfi", "-t", long, "-i", f"color=c={c['colour']}:s={size[0]}x{size[1]}:r={fps}"]
        chain = ["setsar=1"]
    elif c["still"]:
        args = ["-loop", "1", "-framerate", fps, "-t", long, "-i", c["path"]]
        chain = [f"fps={fps}"]
    elif "%" in c["path"].name:
        begin = round(c["in"] * plan.fps) + first
        args = ["-framerate", fps, "-start_number", str(begin), "-i", c["path"]]
        chain = [f"fps={fps}"]
    else:
        info = plan.info(c)["video"]
        if not info:
            raise StudioError(f"{c['name']}: {c['file']} has no picture.")
        source = proxies.get(str(c["path"].resolve()), c["path"])
        span = Fraction(count) / plan.fps * c["speed"]
        at = c["in"] + c["shift"] + Fraction(first) / plan.fps * c["speed"]
        if c.get("reverse"):
            at = c["out"] + c["shift"] - Fraction(first + count) / plan.fps * c["speed"]
        # Half a frame early, so that rounding never skips the frame that was meant.
        begin = max(Fraction(0), at - Fraction(1, 2) / Fraction(info["rate"] if info["fps"] else "30"))
        args = ["-ss", number(begin), "-t", number(span + Fraction(1, 5)), "-i", source]
        chain = ["bwdif=mode=send_frame:deint=interlaced"] if info["interlaced"] else []
        if info["transfer"] in ("smpte2084", "arib-std-b67") and c.get("hdr") != "keep":
            if "zscale" not in ffmpeg_list("filters"):
                raise StudioError(f"{c['file']} is HDR and this ffmpeg has no zscale to turn it into SDR. Install a full ffmpeg, convert the clip first, "
                                  'or set "hdr": "keep" on the clip to take it as it is.')
            chain.append(TONE_MAP)
        chain += [f"setpts=(PTS-STARTPTS)/{float(c['speed']):.9g}", f"fps={fps}:start_time=0"]
        if c.get("reverse"):
            chain += [f"trim=end_frame={count}", "reverse", "setpts=PTS-STARTPTS"]
        chain += ["tpad=stop_mode=clone:stop_duration=1"]
    if c["path"] is not None:
        if over and c.get("width"):
            chain.append(f"scale={round(size[0] * float(c['width']) / 2) * 2}:-2:flags=lanczos")
        else:
            big = 2 if c["still"] and c.get("move") else 1
            fit = fit_filter((size[0] * big, size[1] * big), "pad" if over and "fit" not in c else c.get("fit", plan.data.get("fit", "fill")), c.get("x", 0.5), c.get("y", 0.5))
            for label in ("a", "b", "back", "front"):  # names of their own, since two clips can share a graph
                fit = fit.replace(f"[{label}]", f"[{label}{n}]")
            chain.append(fit.replace(":-1:-1", ":-1:-1:color=black@0") if over else fit)
            if c.get("move"):
                chain.append(moving(c, first, size))
            if big > 1:
                chain.append(f"scale={size[0]}:{size[1]}:flags=lanczos")
    if c.get("filter"):
        chain.append(c["filter"])
    fades = []
    alpha = ":alpha=1" if over else ""
    length = Fraction(c["frames"]) / plan.fps
    if c["fade_in"]:
        fades.append(f"fade=t=in:st=0:d={number(c['fade_in'])}{alpha}")
    if c["fade_out"]:
        fades.append(f"fade=t=out:st={number(length - c['fade_out'])}:d={number(c['fade_out'])}{alpha}")
    if fades:
        chain += [f"setpts=PTS-STARTPTS+{number(Fraction(first) / plan.fps)}/TB", *fades, "setpts=PTS-STARTPTS"]
    return args, chained(n, chain, "format=rgba," if over else "")


def chained(n, chain, start):
    """Joins filters. The blurred fit has branches of its own, which plain commas cannot hold."""
    text = f"[{n}:v:0]{start}"
    for i, part in enumerate(chain):
        text += part if i == 0 else f",{part}"
    return text


def make_picture(plan, piece, out, size, codec, crf, proxies):
    args, graph, count = [], [], piece["frames"]
    fps = rate_text(plan.fps)
    _, pixels, encoder = CODECS[codec]
    for n, c in enumerate(piece["clips"]):
        more, chain = picture(plan, c, piece["at"] - c["start"], count, n, size, proxies)
        args += more
        graph.append(f"{chain},format={'yuv420p' if codec == 'h264' else 'yuv422p10le'},setsar=1,settb=AVTB[p{n}]")
    last = "p0"
    if len(piece["clips"]) == 2:
        kind = piece["clips"][1].get("transition", "fade")
        if not re.fullmatch(r"[a-z]+", kind):
            raise StudioError(f"'{kind}' is not a transition.")
        graph.append(f"[p0]trim=end_frame={count}[q0];[p1]trim=end_frame={count}[q1];[q0][q1]xfade=transition={kind}:duration={number(count / plan.fps)}:offset=0[x]")
        last = "x"
    for i, o in enumerate(piece["over"]):
        n = len(piece["clips"]) + i
        more, chain = picture(plan, o, piece["at"] - o["start"], count, n, size, proxies, over=True)
        args += more
        fade = f",colorchannelmixer=aa={float(o['opacity'])}" if "opacity" in o else ""
        place = f"(W-w)*{float(o.get('x', 0.5))}:(H-h)*{float(o.get('y', 0.5))}" if o.get("width") else "0:0"
        graph.append(f"{chain}{fade}[o{i}];[{last}][o{i}]overlay={place}:eof_action=pass:format=auto[v{i}]")
        last = f"v{i}"
    graph.append(f"[{last}]{TO_709.replace('format=yuv420p', 'format=' + pixels)}[out]")
    part = temp_output(out)
    ticks = plan.fps.numerator * (1 if plan.fps.denominator > 1 else 1000)
    encode(*args, "-filter_complex", ";".join(graph), "-map", "[out]", "-frames:v", str(count), "-r", fps, *encoder, *(["-crf", str(crf)] if codec == "h264" else []),
           *COLOUR, "-video_track_timescale", str(ticks), "-an", part)
    part.replace(out)


def pace(speed):
    """atempo filters for a speed; one alone cannot go under a half."""
    speed, parts = float(speed), []
    while speed < 0.5:
        parts.append("atempo=0.5")
        speed *= 2
    return ",".join([*parts, f"atempo={speed:.9g}"])


def make_sound(plan, begin, end, clips, out):
    """The sound under frames begin to end, to the sample, so nothing drifts over many clips."""
    first, last = (round(Fraction(f * 48000) / plan.fps) for f in (begin, end))
    samples, args, graph = last - first, [], []
    for n, c in enumerate(clips):
        h = plan.heard(c)
        silent = c.get("mute") or h["path"] is None or h["still"] or "%" in h["path"].name or not plan.info(h)["audio"]
        if silent:
            args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            graph.append(f"[{n}:a]atrim=end_sample={samples}[s{n}]")
            continue
        offset = Fraction(begin - c["start"]) / plan.fps * c["speed"]
        span = Fraction(end - begin) / plan.fps * c["speed"]
        at = h["out"] + h["shift"] - offset - span if c.get("reverse") else h["in"] + h["shift"] + offset
        args += ["-ss", number(max(Fraction(0), at)), "-t", number(span + Fraction(1, 10)), "-i", h["path"]]
        chain = ["asetpts=PTS-STARTPTS", "aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo"]
        if c.get("reverse"):
            chain += [f"atrim=0:{number(span)}", "areverse", "asetpts=PTS-STARTPTS"]
        if c["speed"] != 1:
            chain.append(pace(c["speed"]))
        if c.get("audio_filter"):
            chain.append(c["audio_filter"])
        chain += [f"volume={float(c.get('gain', 0))}dB", "aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo", "apad", f"atrim=end_sample={samples}"]
        # A few milliseconds against clicks, only where this clip truly begins or ends; longer where a fade is wanted.
        click = min(Fraction(8, 1000), Fraction(samples, 48000 * 4))
        if len(clips) == 1:
            starts, ends = max(click, c["fade_in"]), max(click, c["fade_out"])
            if not any(s + d == begin for s, d, _a, _b in plan.joins):  # after a dissolve the sound simply runs on
                chain.append(f"afade=t=in:d={number(starts)}")
            if not any(s == end for s, _d, _a, _b in plan.joins):
                chain.append(f"afade=t=out:st={number(Fraction(samples, 48000) - ends)}:d={number(ends)}")
        graph.append(f"[{n}:a:0]{','.join(chain)}[s{n}]")
    label = "s0"
    if len(clips) == 2:
        graph.append(f"[s0]afade=t=out:ss=0:ns={samples}:curve=qsin[f0];[s1]afade=t=in:ss=0:ns={samples}:curve=qsin[f1];[f0][f1]amix=inputs=2:normalize=0[mix]")
        label = "mix"
    part = temp_output(out)
    encode(*args, "-filter_complex", ";".join(graph), "-map", f"[{label}]", "-c:a", "pcm_s24le", "-ar", "48000", "-rf64", "auto", part)
    part.replace(out)


def with_sounds(plan, voice):
    """The clips' own sound with the `sounds` of the list under and over it. Those marked duck give way to speech."""
    args, graph, plain, under = [*voice], [], [], []
    for n, s in enumerate(plan.sounds, 1):
        if not plan.info(s)["audio"]:
            raise StudioError(f"{s['name']}: {s['file']} has no sound.")
        args += ["-ss", number(s["in"]), "-t", number(s["out"] - s["in"]), "-i", s["path"]]
        long = Fraction(s["frames"]) / plan.fps
        fades = f",afade=t=in:d={number(s['fade_in'])}" if s["fade_in"] else ""
        fades += f",afade=t=out:st={number(long - s['fade_out'])}:d={number(s['fade_out'])}" if s["fade_out"] else ""
        graph.append(f"[{n}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,{pace(s['speed'])},atrim=0:{number(long)},asetpts=PTS-STARTPTS"
                     f"{fades},volume={float(s.get('gain', 0))}dB,adelay={round(Fraction(s['start'] * 48000) / plan.fps)}S:all=1[t{n}]")
        (under if s.get("duck") else plain).append(f"[t{n}]")
    ends = f"apad,atrim=end_sample={round(Fraction(plan.frames * 48000) / plan.fps)}"
    graph.append("[0:a:0]aformat=sample_fmts=fltp:channel_layouts=stereo" + (",asplit[voice][key]" if under else "[voice]"))
    if under:
        graph.append(f"{''.join(under)}amix=inputs={len(under)}:normalize=0:duration=longest,{ends}[music]")
        graph.append("[music][key]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=450:knee=6[low]")
    parts = ["[voice]", *(["[low]"] if under else []), *plain]
    graph.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0:duration=longest,{ends}[a]")
    return args, ["-filter_complex", ";".join(graph), "-map", "[a]"]


def stamp_of(plan, clips):
    """What a finished piece depends on. When any of it changes, the piece is made again."""
    facts = []
    for c in clips:
        for path in {str(c["path"]), str(plan.heard(c)["path"])}:
            if path != "None" and "%" not in path:
                s = Path(path).stat()
                facts += [path, s.st_size, s.st_mtime_ns]
            elif "%" in path:
                folder = Path(path).parent
                facts += [path, sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in folder.iterdir() if p.suffix == Path(path).suffix)]
        facts.append({k: str(v) for k, v in c.items() if k not in ("note", "name", "start", "path")})
    return facts


def key_of(*facts):
    return hashlib.sha256(json.dumps(facts, sort_keys=True, default=str).encode()).hexdigest()[:16]


def concat(files, lengths, out):
    """A list for ffmpeg with exact lengths, so rounding never adds up."""
    lines, at = ["ffconcat version 1.0"], Fraction(0)
    for f, n in zip(files, lengths):
        long = round(at + n, 6) - round(at, 6)
        at += n
        lines += [f"file '{f.name}'", f"duration {float(long):.6f}"]
    write_text(out, "\n".join(lines) + "\n")
    return ["-f", "concat", "-safe", "0", "-i", out]


def assemble(argv):
    a = argparse.ArgumentParser(prog="studio.py assemble", description="Cut and join footage of any length from a cut list. Finished pieces are kept: a stopped "
                                "job carries on, and a changed line makes only its own piece again.",
                                formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog="The list and everything it can hold is described in video-edit/references/cut-list.md.")
    a.add_argument("list")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--work", help="folder for the finished pieces (default: beside the output, NAME_clips)")
    a.add_argument("--crf", type=int, default=16, help="quality of H.264; lower is better (default 16)")
    a.add_argument("--codec", choices=sorted(CODECS), default="h264", help="prores makes a 10-bit master as .mov (default h264)")
    a.add_argument("--proxies", help="folder made by `studio proxy`: a fast, half-size version for looking at the cut")
    a.add_argument("--from", dest="begin", type=float, help="only from this second of the film")
    a.add_argument("--to", dest="end", type=float, help="only up to this second of the film")
    a.add_argument("--check", action="store_true", help="read the list, show the timeline, make nothing")
    a.add_argument("--tidy", action="store_true", help="afterwards delete pieces this version no longer uses")
    o = a.parse_args(argv)
    plan, out = Plan(o.list), Path(o.out)
    if o.codec == "prores" and out.suffix.lower() != ".mov":
        raise StudioError("ProRes goes into a .mov file.")
    if out.resolve() in {c["path"].resolve() for c in [*plan.clips, *plan.cover, *plan.over, *plan.sounds] if c["path"]}:
        raise StudioError("The output would replace one of the source files.")
    pieces, voices = plan.pictures(), plan.voices()
    seconds = float(Fraction(plan.frames) / plan.fps)
    if o.check:
        for c in plan.clips:
            say(f"{clock(float(c['start'] / plan.fps)):>9}  {float(c['frames'] / plan.fps):7.2f} s  {c.get('file', c.get('colour'))}  {c.get('note', '')}".rstrip())
        say(f"{len(plan.clips)} clips, {len(plan.cover)} covers, {len(plan.over)} overlays, {len(plan.sounds)} sounds: {clock(seconds)} at {rate_text(plan.fps)}")
        return
    if o.begin is not None or o.end is not None:
        first, last = round((o.begin or 0) * plan.fps), min(plan.frames, round((o.end or seconds) * plan.fps))
        pieces = [p for p in pieces if p["at"] < last and p["at"] + p["frames"] > first]
        if not pieces:
            raise StudioError("Nothing of the film lies between --from and --to.")
        low, high = pieces[0]["at"], pieces[-1]["at"] + pieces[-1]["frames"]
        if plan.sounds:
            say("  ! music and sounds of the list are left out of a part")
            plan.sounds = []
        voices = [(max(b, low), min(e, high), c) for b, e, c in voices if b < high and e > low and (len(c) == 1 or (b >= low and e <= high))]
        plan.frames, seconds = high - low, float(Fraction(high - low) / plan.fps)
    size, proxies = (plan.width, plan.height), {}
    if o.proxies:
        size = tuple(max(2, round(x / 4) * 2) for x in size)
        index = read_json(Path(o.proxies) / "proxies.json")
        proxies = {k: Path(o.proxies) / v for k, v in index.items()}
    work = Path(o.work) if o.work else out.parent / f"{out.stem}_clips"
    work.mkdir(parents=True, exist_ok=True)
    need = size[0] * size[1] * float(plan.fps) * seconds * (3.6 if o.codec == "prores" else 0.25) / 8 * 2
    free = shutil.disk_usage(work).free
    if need > free * 0.9:
        raise StudioError(f"This may need about {need / 1e9:.0f} GB and only {free / 1e9:.0f} GB are free. Free some space, or use --work on another disk.")
    made, films, sounds, began = 0, [], [], time.monotonic()
    for i, p in enumerate(pieces, 1):
        shown = [p["at"] - c["start"] for c in [*p["clips"], *p["over"]]]
        key = key_of("picture", stamp_of(plan, [*p["clips"], *p["over"]]), shown, p["frames"], plan.fps, size, o.codec, o.crf, plan.data.get("fit"), bool(proxies))
        file = work / f"{key}{CODECS[o.codec][0]}"
        if not file.exists():
            make_picture(plan, p, file, size, o.codec, o.crf, proxies)
            made += 1
            if made % 20 == 0:
                say(f"  {i} of {len(pieces)} pieces, {time.monotonic() - began:.0f} s")
        films.append(file)
    for begin, end, clips in voices:
        file = work / f"{key_of('sound', stamp_of(plan, clips), [begin - c['start'] for c in clips], end - begin, begin * 48000 % plan.fps.numerator, plan.fps)}.wav"
        if not file.exists():
            make_sound(plan, begin, end, clips, file)
        sounds.append(file)
    picture_list = concat(films, [Fraction(p["frames"]) / plan.fps for p in pieces], work / "picture.txt")
    voice_list = concat(sounds, [Fraction(e - b) / plan.fps for b, e, _ in voices], work / "sound.txt")
    part = temp_output(out)
    ticks = plan.fps.numerator * (1 if plan.fps.denominator > 1 else 1000)
    audio = ["-c:a", "pcm_s24le"] if o.codec == "prores" else ["-c:a", "aac", "-b:a", "320k"]
    extra, chain = [], ["-map", "1:a:0"]
    mixed = work / "mixed.wav"
    if plan.sounds:
        args, chain = with_sounds(plan, voice_list)
        encode(*args, *chain, "-c:a", "pcm_s24le", "-rf64", "auto", mixed)
        extra, chain = ["-i", mixed], ["-map", "1:a:0"]
    encode(*picture_list, *(extra or voice_list), "-map", "0:v:0", *chain, "-c:v", "copy", *audio, "-video_track_timescale", str(ticks), "-movflags", "+faststart", part)
    part.replace(out)
    mixed.unlink(missing_ok=True)
    if o.tidy:
        keep = {f.name for f in [*films, *sounds]}
        for f in work.iterdir():
            if f.suffix in (".mov", ".wav") and f.name not in keep:
                f.unlink()
    say(f"{len(plan.clips)} clips in {len(pieces)} pieces ({made} new), {seconds:.2f} s: {out}")


def main(name, argv):
    return {"pauses": pauses, "assemble": assemble}[name](argv)
