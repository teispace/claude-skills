"""Cutting footage from a list. The list is a small JSON file a person can read and change:

    {"fps": 30, "width": 1080, "height": 1920, "clips": [
      {"file": "talk.mp4", "in": 1.20, "out": 4.85, "x": 0.4, "note": "best take"}]}

Seconds are counted in the source file. Each clip is made on its own and kept, so changing one line
only makes that clip again.
"""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path

from .core import StudioError, encode, ffmpeg, find_tool, probe, read_json, run, say, temp_output, write_json, write_text
from .render import COLOUR, TO_709, fit_filter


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


def pauses(argv):
    a = argparse.ArgumentParser(prog="studio.py pauses", description="Find the pauses in speech and write a cut list without them. "
                                "Nothing is cut until `assemble` runs, so look the list over first.")
    a.add_argument("file")
    a.add_argument("-o", "--out", required=True, help="cut list to write (.json)")
    a.add_argument("--level", type=float, help="quieter than this is a pause, in dB (default: 16 under the average level)")
    a.add_argument("--pause", type=float, default=0.6, help="shortest pause to take out, in seconds (default 0.6)")
    a.add_argument("--pad", type=float, default=0.12, help="air kept around speech, in seconds (default 0.12)")
    a.add_argument("--shortest", type=float, default=0.25, help="drop pieces shorter than this (default 0.25)")
    o = a.parse_args(argv)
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
    out = Path(o.out)
    data = {"clips": [{"file": beside(o.file, out), "in": round(x, 3), "out": round(y, 3)} for x, y in parts]}
    if info["video"]:
        v = info["video"]
        data = {"fps": round(v["fps"]) or 30, "width": v["width"] // 2 * 2, "height": v["height"] // 2 * 2, **data}
    write_json(out, data)
    kept = sum(y - x for x, y in parts)
    say(f"{len(parts)} pieces, {kept:.1f} s of {info['duration']:.1f} s kept, pauses under {level:.0f} dB. Cut list: {out}")


def beside(path, cut_list):
    """The path from the cut list's folder, so the project can move. Another Windows drive has no such path."""
    try:
        return Path(os.path.relpath(Path(path).resolve(), cut_list.resolve().parent)).as_posix()
    except ValueError:
        return str(Path(path).resolve())


def clip_file(clip, folder):
    p = Path(clip["file"])
    p = p if p.is_absolute() else folder / p
    if not p.is_file():
        raise StudioError(f"{clip['file']} was not found beside the cut list.")
    return p


def make_clip(clip, source, plan, out, crf):
    fps, size = plan["fps"], (plan["width"], plan["height"])
    begin, end, speed = float(clip["in"]), float(clip["out"]), float(clip.get("speed", 1))
    info = probe(source)
    if not 0 <= begin < end:
        raise StudioError(f"{source.name}: in ({begin}) must be before out ({end}).")
    if end > (info["duration"] or 0) + 0.05:
        raise StudioError(f"{source.name} is {info['duration']:.2f} s long; the list asks for {end:.2f}.")
    if not info["video"]:
        raise StudioError(f"{source.name} has no picture.")
    if not 0.5 <= speed <= 2:
        raise StudioError("speed must be between 0.5 and 2.")
    # The sound is as long as the frames, to the sample, so nothing drifts over many clips.
    frames = max(1, round((end - begin) / speed * fps))
    long = frames / fps
    fit = fit_filter(size, clip.get("fit", plan.get("fit", "fill")), clip.get("x", 0.5), clip.get("y", 0.5))
    graph = [f"[0:v:0]setpts=(PTS-STARTPTS)/{speed},fps={fps}:start_time=0,tpad=stop_mode=clone:stop_duration=1,{fit},{clip['filter'] + ',' if clip.get('filter') else ''}{TO_709}[v]"]
    fade = min(0.008, long / 4)  # a few milliseconds, against clicks at the cut
    tidy = f"apad,atrim=0:{long:.6f},afade=t=in:d={fade:.4f},afade=t=out:st={long - fade:.6f}:d={fade:.4f}"
    extra = []
    if info["audio"] and not clip.get("mute"):
        graph.append(f"[0:a:0]asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,atempo={speed},"
                     f"volume={float(clip.get('gain', 0))}dB,{tidy}[a]")
    else:
        extra = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        graph.append(f"[1:a]atrim=0:{long:.6f}[a]")
    part = temp_output(out)
    encode("-ss", f"{begin:.4f}", "-t", f"{end - begin + 0.1:.4f}", "-i", source, *extra, "-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
           "-frames:v", str(frames), "-r", str(fps), "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-bf", "2", *COLOUR,
           "-c:a", "pcm_s16le", part)
    part.replace(out)
    return frames


def assemble(argv):
    a = argparse.ArgumentParser(prog="studio.py assemble", description="Cut and join footage from a cut list. " + __doc__.split("\n\n")[-1].strip(),
                                formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog="Each clip may also have: speed (0.5 to 2), gain (dB), mute, fit (fill, pad, blur), x and y (0 to 1, where "
                                       "`fill` crops),\nfilter (any ffmpeg video filter, for colour), and note.")
    a.add_argument("list")
    a.add_argument("-o", "--out", required=True)
    a.add_argument("--work", help="folder for the finished clips (default: beside the output, _clips)")
    a.add_argument("--crf", type=int, default=16, help="quality of the joined file; lower is better (default 16)")
    o = a.parse_args(argv)
    plan, folder, out = read_json(o.list), Path(o.list).resolve().parent, Path(o.out)
    if not plan.get("clips"):
        raise StudioError("The cut list has no clips.")
    first = probe(clip_file(plan["clips"][0], folder))["video"] or {}
    plan.setdefault("fps", round(first.get("fps") or 30))
    plan.setdefault("width", (first.get("width") or 1920) // 2 * 2)
    plan.setdefault("height", (first.get("height") or 1080) // 2 * 2)
    if out.resolve() in {clip_file(c, folder).resolve() for c in plan["clips"]}:
        raise StudioError("The output would replace one of the source files.")
    work = Path(o.work) if o.work else out.parent / f"{out.stem}_clips"
    work.mkdir(parents=True, exist_ok=True)
    made, names, total = 0, [], 0
    for i, clip in enumerate(plan["clips"], 1):
        if not {"file", "in", "out"} <= set(clip):
            raise StudioError(f"Clip {i} needs file, in and out.")
        source = clip_file(clip, folder)
        s = source.stat()
        key = json.dumps([{k: v for k, v in clip.items() if k != "note"}, str(source), s.st_size, s.st_mtime_ns, plan["fps"], plan["width"],
                          plan["height"], plan.get("fit"), o.crf], sort_keys=True)
        file = work / f"{hashlib.sha256(key.encode()).hexdigest()[:16]}.mkv"
        if not file.exists():
            make_clip(clip, source, plan, file, o.crf)
            made += 1
        names.append(file.name)
        total += max(1, round((float(clip["out"]) - float(clip["in"])) / float(clip.get("speed", 1)) * plan["fps"]))
    write_text(work / "list.txt", "".join(f"file '{n}'\n" for n in names))
    part = temp_output(out)
    part.parent.mkdir(parents=True, exist_ok=True)
    run([find_tool("ffmpeg", True), "-hide_banner", "-nostdin", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", work / "list.txt",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", part])
    part.replace(out)
    say(f"{len(names)} clips ({made} new), {total / plan['fps']:.2f} s: {out}")


def main(name, argv):
    return {"pauses": pauses, "assemble": assemble}[name](argv)
