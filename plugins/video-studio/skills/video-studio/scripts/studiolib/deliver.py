"""Upload files from a master. The master itself is never changed."""

import argparse
import hashlib
import json
import shutil
from fractions import Fraction
from pathlib import Path

from .check import PRESETS, examine, preset
from .core import StudioError, encode, loudness, probe, read_json, say, temp_output, write_text
from .mix import even_out
from .render import COLOUR, fit_filter


PART = 300  # seconds; a longer film is encoded in parts of this length, so a stopped job can carry on


def picture_parts(master, info, graph, settings, out):
    """The picture of a long film, in finished parts beside the output. A second run keeps what is there."""
    rate = Fraction(info["video"]["rate"])
    total = round(info["duration"] * rate)
    s = Path(master).stat()
    key = hashlib.sha256(json.dumps([str(Path(master).resolve()), s.st_size, s.st_mtime_ns, graph, settings]).encode()).hexdigest()[:12]
    folder = out.with_name(f"{out.stem}_parts")
    folder.mkdir(parents=True, exist_ok=True)
    each, lines = round(PART * rate), ["ffconcat version 1.0"]
    for n, at in enumerate(range(0, total, each)):
        file = folder / f"{key}-{n:04}.mp4"
        if not file.exists():
            part = temp_output(file)
            begin = max(0, float((at - Fraction(1, 2)) / rate))
            encode("-ss", f"{begin:.6f}", "-i", master, "-filter_complex", graph.replace("[0:v:0]", "[0:v:0]setpts=PTS-STARTPTS,", 1), "-map", "[v]", "-frames:v", str(min(each, total - at)),
                   *settings, "-an", part)
            part.replace(file)
            say(f"  part {n + 1} of {-(-total // each)}")
        lines += [f"file '{file.name}'"]
    write_text(folder / "list.txt", "\n".join(lines) + "\n")
    return folder


def make(master, name, p, out, fit, x, y, fps, keep=False):
    info = probe(master)
    v, a = info["video"], info["audio"]
    if not v:
        raise StudioError(f"{master} has no picture.")
    if v["transfer"] in ("smpte2084", "arib-std-b67"):
        raise StudioError("The master is HDR. Turn it into SDR with a tone map a person has looked at, then deliver that.")
    size = p.get("size") or [v["width"], v["height"]]
    shape, wanted = v["width"] / v["height"], size[0] / size[1]
    if abs(shape / wanted - 1) > 0.02 and not fit:
        raise StudioError(f"The master is {v['width']}x{v['height']} and {name} is {size[0]}x{size[1]}: another shape. Compose that shape again from the scenes "
                          "(`render --shape`). If a crop is truly good enough, say so with --fit fill, pad or blur.")
    if size[0] > v["width"] * 1.02:
        say(f"  ! {name} is larger than the master. Enlarging adds no detail.")
    rate = fps or v["fps"]
    video = [fit_filter(size, fit or "fill", x, y)]
    if fps and fps != v["fps"]:
        video.append(f"fps={fps}")
    part, sound = temp_output(out), out.with_name(out.stem + ".part.wav")
    prores = p["codec"] == "prores"
    pixels = "yuv422p10le" if prores else "yuv420p"
    video.append(f"scale=out_color_matrix=bt709:out_range=tv,format={pixels},setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv")
    try:
        args = ["-i", master]
        if a:
            if p.get("lufs") is not None and loudness(master)["lufs"] is not None:
                # 0.5 dB of room, because AAC raises peaks a little.
                even_out(master, sound, p["lufs"], p["peak"] - 0.5, ["-c:a", "pcm_s24le", "-rf64", "auto"])
            else:
                encode("-i", master, "-map", "0:a:0", "-c:a", "pcm_s24le", "-ar", "48000", "-rf64", "auto", sound)
            args += ["-i", sound]
        graph = f"[0:v:0]{','.join(video)}[v]" if ";" not in video[0] else f"[0:v:0]{video[0]}[f];[f]{','.join(video[1:])}[v]"
        long = info["duration"] > PART * 3 and v["constant_rate"] and not fps and not prores
        code = []
        if prores:
            code += ["-c:v", "prores_ks", "-profile:v", "3", "-vendor", "apl0"]
            speech = ["-c:a", "pcm_s24le"]
        else:
            gop = max(1, round(rate / 2))
            code += ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-bf", "2", "-g", str(gop), "-flags", "+cgop"]
            if "mbps" in p:
                m = p["mbps"]["60" if rate > 31 else "30"]
                # Quality decides; the platform's advised rate is the ceiling.
                code += ["-crf", "17", "-maxrate", f"{m}M", "-bufsize", f"{m * 2}M"]
            else:
                code += ["-crf", str(p.get("crf", 20))]
            speech = ["-movflags", "+faststart"]
            if a:
                speech += ["-c:a", "aac", "-b:a", f"{p['audio_kbps']}k", "-ar", "48000", "-ac", "2"]
        tags = ["-map_metadata", "0" if keep else "-1", *([] if keep else ["-map_chapters", "-1"])]
        if long:
            folder = picture_parts(master, info, graph, [*code, *COLOUR, "-video_track_timescale", str(Fraction(v["rate"]).numerator * (1 if "/1001" in v["rate"] else 1000))], out)
            args = ["-f", "concat", "-safe", "0", "-i", folder / "list.txt", *args[2:], *(["-i", master] if keep else [])]
            if keep:
                tags = ["-map_metadata", "2" if a else "1", "-map_chapters", "2" if a else "1"]
            encode(*args, "-map", "0:v:0", *(["-map", "1:a:0"] if a else []), "-c:v", "copy", *speech, *tags, part)
            shutil.rmtree(folder)
        else:
            encode(*args, "-filter_complex", graph, "-map", "[v]", *(["-map", "1:a:0"] if a else []), *code, *speech, *COLOUR, *tags, part)
        part.replace(out)
    finally:
        sound.unlink(missing_ok=True)
        part.unlink(missing_ok=True)


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py deliver", description="Make the upload files from a master, and check each one.")
    a.add_argument("master", nargs="?")
    a.add_argument("--for", dest="targets", nargs="+", help="presets, such as youtube shorts reels")
    a.add_argument("--list", action="store_true", help="show the presets, their sources and what is not certain")
    a.add_argument("-o", "--out", help="folder (default: the master's folder)")
    a.add_argument("--name", help="start of the file names (default: the master's name)")
    a.add_argument("--fit", choices=("fill", "pad", "blur"), help="allow another shape: crop, bars, or a blurred copy behind")
    a.add_argument("--x", type=float, default=0.5, help="where --fit fill crops, 0 left to 1 right")
    a.add_argument("--y", type=float, default=0.5, help="0 top to 1 bottom")
    a.add_argument("--fps", type=float, help="another frame rate (default: the master's, which is what platforms ask for)")
    a.add_argument("--keep-tags", action="store_true", help="keep the title, chapters and other tags of the master (default: remove them all)")
    o = a.parse_args(argv)
    if o.list:
        data = read_json(PRESETS)
        say(f"Checked on {data['checked']}. {data['note']}")
        for n, p in data["presets"].items():
            say(f"\n{n}: {p['for']}" + (f", {p['size'][0]}x{p['size'][1]}" if p.get("size") else ""))
            for s in p["sources"]:
                say(f"  source: {s}")
            for s in p["unsure"]:
                say(f"  not certain: {s}")
        return 0
    if not o.master or not o.targets:
        a.error("give a master and --for, or --list")
    master = Path(o.master)
    folder, bad = Path(o.out) if o.out else master.parent, 0
    for name in o.targets:
        p = preset(name)
        out = folder / f"{o.name or master.stem}-{name}{'.mov' if p['codec'] == 'prores' else '.mp4'}"
        if out.resolve() == master.resolve():
            raise StudioError("That would replace the master.")
        make(master, name, p, out, o.fit, o.x, o.y, o.fps, o.keep_tags)
        _info, notes = examine(out, p, silent_ok=True)
        wrong = [f"{s}: {t}" for r, s, t in notes if r == "wrong"]
        bad += len(wrong)
        say(f"{out} ({out.stat().st_size / 1e6:.1f} MB)" + "".join(f"\n  wrong: {w}" for w in wrong))
    return 1 if bad else 0
