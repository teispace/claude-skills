"""Voice, music and effects at the frames written in beats.json, with the music out of the voice's way."""

import argparse
import json
import re
from pathlib import Path

from .beats import load
from .core import StudioError, encode, ffmpeg, probe, resolve, say, temp_output, video_dir


def even_out(source, out, lufs=-14.0, peak=-1.5, extra=()):
    """Two-pass loudness: measure, then one steady change of level where the peaks allow it."""
    aim = f"loudnorm=I={lufs}:TP={peak}:LRA=20"
    text = ffmpeg("-i", source, "-map", "0:a:0", "-af", aim + ":print_format=json", "-f", "null", "-").stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", text)
    found = json.loads(m.group(0)) if m else {}
    if not found or "inf" in found["input_i"]:
        raise StudioError("The mix is silent, so its loudness cannot be set.")
    measured = ":".join(f"measured_{k}={found[f'input_{v}']}" for k, v in (("I", "i"), ("TP", "tp"), ("LRA", "lra"), ("thresh", "thresh")))
    part = temp_output(out)
    encode("-i", source, "-map", "0:a:0", "-af", f"{aim}:{measured}:offset={found['target_offset']}:linear=true,aresample=48000", *extra, part)
    part.replace(out)
    return found


def build(grid, video, duck):
    """The inputs and the filter graph for one mix."""
    fps, total = grid["fps"], grid["length"] / grid["fps"]
    args, graph = [], []

    def track(item, at=0):
        n = len(args) // 2
        args.extend(["-i", resolve(item["file"], video)])
        # Exact samples, not rounded milliseconds.
        delay = round(at * 48000 / fps)
        begin = float(item.get("from") or 0)
        cut = f"atrim=start={begin}," if begin else ""
        graph.append(f"[{n}:a:0]{cut}asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                     f"volume={float(item.get('gain') or 0)}dB,adelay={delay}S:all=1[t{n}]")
        return f"[t{n}]"

    def group(tracks, name):
        join = f"amix=inputs={len(tracks)}:normalize=0:duration=longest," if len(tracks) > 1 else ""
        graph.append(f"{''.join(tracks)}{join}apad,atrim=0:{total:.6f}[{name}]")

    out = []
    voice = [track(v, v["at"]) for v in grid.get("voice") or []]
    music = grid.get("music") if (grid.get("music") or {}).get("file") else None
    if music:
        name, fade = track(music, music.get("at", 0)), float(music.get("fade", 1.5))
        end = f",afade=t=out:st={max(0, total - fade):.3f}:d={fade}" if fade else ""
        graph.append(f"{name}apad,atrim=0:{total:.6f}{end}[music]")
    if voice:
        group(voice, "speech")
        if music and duck > 0:
            graph.append("[speech]asplit[speech1][key]")
            # The deeper the wish, the harder the squeeze. The slow release keeps the music from pumping between words.
            graph.append(f"[music][key]sidechaincompress=threshold=0.02:ratio={max(1.5, duck / 2):g}:attack=15:release=450:knee=6[under]")
            out += ["[speech1]", "[under]"]
        else:
            out += ["[speech]"] + (["[music]"] if music else [])
    elif music:
        out.append("[music]")
    if grid.get("sounds"):
        group([track(s, s["at"]) for s in grid["sounds"]], "effects")
        out.append("[effects]")
    if not out:
        raise StudioError("beats.json has no voice, music or sounds yet.")
    graph.append(f"{''.join(out)}amix=inputs={len(out)}:normalize=0:duration=longest,atrim=0:{total:.6f}[mix]")
    return args, ";".join(graph)


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py mix", description="Mix the voice, music and sounds in beats.json into work/mix.wav.")
    a.add_argument("video", nargs="?")
    a.add_argument("--lufs", type=float, default=-14, help="loudness (default -14; European television uses -23)")
    a.add_argument("--peak", type=float, default=-1.5, help="highest true peak in dBTP (default -1.5)")
    a.add_argument("--duck", type=float, default=12, help="how strongly the voice pushes the music down; 0 is off (default 12)")
    a.add_argument("-o", "--out")
    o = a.parse_args(argv)
    video = video_dir(o.video)
    grid = load(video)
    args, graph = build(grid, video, o.duck)
    out = Path(o.out) if o.out else video / "work" / "mix.wav"
    raw = temp_output(out).with_suffix(".raw.wav")
    try:
        encode(*args, "-filter_complex", graph, "-map", "[mix]", "-c:a", "pcm_f32le", raw)
        even_out(raw, out, o.lufs, o.peak, ["-c:a", "pcm_s24le"])
    finally:
        raw.unlink(missing_ok=True)
    say(f"{out}: {probe(out)['duration']:.2f} s. Someone must listen to it: no tool here can hear.")

