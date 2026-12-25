"""Measures a finished file. It finds what can be measured; it cannot tell whether the film is good."""

import argparse
import json
import re
import sys
from pathlib import Path

from .core import StudioError, clock, encode, ffmpeg, loudness, probe, read_json, say

PRESETS = Path(__file__).resolve().parents[2] / "assets" / "presets.json"


def preset(name):
    table = read_json(PRESETS)["presets"]
    if name not in table:
        raise StudioError(f"No preset '{name}'. One of: {', '.join(table)}")
    return table[name]


def has_faststart(path):
    """Whether the index comes before the pictures, so a film plays before it is fully loaded."""
    with open(path, "rb") as f:
        while True:
            head = f.read(8)
            if len(head) < 8:
                return None
            size, kind = int.from_bytes(head[:4], "big"), head[4:8]
            if kind in (b"moov", b"mdat"):
                return kind == b"moov"
            if size == 1:
                size = int.from_bytes(f.read(8), "big") - 8
            if size < 8:
                return None
            f.seek(size - 8, 1)


def stretches(path):
    """Black, frozen and silent parts, as {"black": [(start, end)], ...}."""
    text = ffmpeg("-i", path, "-map", "0:v:0", "-vf", "scale=480:-2,blackdetect=d=0.2:pix_th=0.06,freezedetect=n=-60dB:d=1.5", "-an", "-f", "null", "-").stderr
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", text)]
    starts, ends = re.findall(r"freeze_start: ([\d.]+)", text), re.findall(r"freeze_end: ([\d.]+)", text)
    return {"black": black, "frozen": [(float(s), float(ends[i]) if i < len(ends) else None) for i, s in enumerate(starts)]}


def quiet_parts(path):
    text = ffmpeg("-i", path, "-map", "0:a:0", "-af", "silencedetect=n=-55dB:d=1.5", "-f", "null", "-").stderr
    starts, ends = re.findall(r"silence_start: (-?[\d.]+)", text), re.findall(r"silence_end: (-?[\d.]+)", text)
    return [(max(0, float(s)), float(ends[i]) if i < len(ends) else None) for i, s in enumerate(starts)]


def examine(path, want=None, silent_ok=False):
    """A list of (result, subject, text), where result is ok, look or wrong."""
    want = want or {}
    info = probe(path)
    v, a, notes = info["video"], info["audio"], []
    def add(result, subject, text):
        return notes.append((result, subject, text))
    if not v:
        raise StudioError(f"{path} has no picture.")
    size = f"{v['width']}x{v['height']}"
    if want.get("size"):
        add("ok" if [v["width"], v["height"]] == want["size"] else "wrong", "size", f"{size}, wanted {want['size'][0]}x{want['size'][1]}")
    else:
        add("ok" if not v["width"] % 2 and not v["height"] % 2 else "wrong", "size", size)
    add("ok" if v["constant_rate"] else "look", "frame rate", f"{v['fps']:g} fps" + ("" if v["constant_rate"] else ", not constant; some editors lose sync"))
    codec = {"prores": "prores", "h264": "h264"}.get(want.get("codec"))
    add("ok" if not codec or v["codec"] == codec else "wrong", "codec", f"{v['codec']} {v['profile'] or ''}".strip())
    if v["codec"] in ("h264", "hevc", "av1", "vp9"):
        ok = v["pixels"] in ("yuv420p", "yuv420p10le")
        add("ok" if ok else "wrong", "pixels", v["pixels"] + ("" if ok else "; many players and phones need yuv420p"))
    tags = [v["matrix"], v["primaries"], v["transfer"]]
    if v["transfer"] in ("smpte2084", "arib-std-b67"):
        add("look", "colour", "HDR. Check it on an HDR screen and look at the SDR version too")
    else:
        add("ok" if tags == ["bt709"] * 3 else "look", "colour", "BT.709" if tags == ["bt709"] * 3 else f"tags are {', '.join(t or 'missing' for t in tags)}; untagged colour shifts between players")
    if v["sar"] not in (None, "1:1", "0:1"):
        add("wrong", "pixel shape", f"{v['sar']}, should be square")
    if Path(path).suffix.lower() in (".mp4", ".mov", ".m4v") and want.get("codec") != "prores":
        fast = has_faststart(path)
        add("ok" if fast else "look", "start", "plays while loading" if fast else "the index is at the end; add -movflags +faststart")
    long = info["duration"] or 0
    top = want.get("max_seconds")
    add("wrong" if top and long > top + 0.05 else "ok", "length", f"{long:.2f} s" + (f", at most {top}" if top else ""))
    mb = (info["bytes"] or 0) / 1e6
    if want.get("max_mb"):
        add("ok" if mb <= want["max_mb"] else "wrong", "file size", f"{mb:.1f} MB, at most {want['max_mb']}")
    found = stretches(path)
    def span(parts):
        return ", ".join(f"{clock(s)}-{clock(e) if e is not None else 'end'}" for s, e in parts[:6])
    add("look" if found["black"] else "ok", "black", span(found["black"]) if found["black"] else "none")
    if found["black"] and found["black"][0][0] < 0.05:
        add("look", "first frame", "black; it is the picture people see before they press play")
    add("look" if found["frozen"] else "ok", "still for over 1.5 s", span(found["frozen"]) if found["frozen"] else "none")
    if not a:
        add("ok" if silent_ok else "look", "sound", "there is none")
        return info, notes
    if v["duration"] and a["duration"]:
        gap = abs(v["duration"] - a["duration"])
        add("ok" if gap <= max(0.05, 2 / (v["fps"] or 30)) else "wrong", "picture and sound", f"differ by {gap * 1000:.0f} ms in length")
    add("ok" if a["rate"] == 48000 else "look", "sound rate", f"{a['rate']} Hz, {a['channels']} channels")
    loud, aim, peak = loudness(path), want.get("lufs"), want.get("peak", -1)
    if loud["lufs"] is None:
        add("wrong", "loudness", "silent")
    else:
        add("ok" if aim is None or abs(loud["lufs"] - aim) <= 1 else "wrong", "loudness", f"{loud['lufs']} LUFS" + (f", wanted {aim}" if aim is not None else ""))
        add("ok" if loud["true_peak"] is not None and loud["true_peak"] <= peak + 0.1 else "wrong", "true peak", f"{loud['true_peak']} dBTP, at most {peak}")
        quiet = quiet_parts(path)
        add("look" if quiet else "ok", "silence over 1.5 s", span(quiet) if quiet else "none")
    return info, notes


def safe(argv):
    a = argparse.ArgumentParser(prog="studio.py safe", description="Show the area the apps cover on a frame. Words, faces and logos belong outside the red.")
    a.add_argument("file", help="film or picture")
    a.add_argument("--for", dest="target", required=True, help="a preset with a safe area: shorts, reels, tiktok")
    a.add_argument("--at", type=float, default=0, help="seconds")
    a.add_argument("-o", "--out", required=True)
    o = a.parse_args(argv)
    p = preset(o.target)
    if "safe" not in p:
        raise StudioError(f"There is no safe area for {o.target}.")
    t, r, b, l = p["safe"]
    red = "color=red@0.35:t=fill"
    boxes = [f"0:0:iw:ih*{t}", f"0:ih*(1-{b}):iw:ih*{b}", f"0:ih*{t}:iw*{l}:ih*(1-{t}-{b})", f"iw*(1-{r}):ih*{t}:iw*{r}:ih*(1-{t}-{b})"]
    Path(o.out).parent.mkdir(parents=True, exist_ok=True)
    encode("-ss", str(o.at), "-i", o.file, "-frames:v", "1", "-vf", ",".join(f"drawbox={x}:{red}" for x in boxes), "-update", "1", o.out)
    if not Path(o.out).is_file():
        raise StudioError(f"No frame at {o.at} s.")
    say(o.out, *[f"\n  not certain: {u}" for u in p["unsure"]])


def main(name, argv):
    if name == "safe":
        return safe(argv)
    a = argparse.ArgumentParser(prog="studio.py check", description="Measure a finished file against what a platform asks for. "
                                "`look` needs a person's eye, `wrong` needs mending. Ends with 1 when something is wrong.")
    a.add_argument("file")
    a.add_argument("--for", dest="target", help="a preset, such as youtube, shorts, reels")
    a.add_argument("--silent", action="store_true", help="the film has no sound on purpose")
    a.add_argument("--json", action="store_true")
    o = a.parse_args(argv)
    info, notes = examine(o.file, preset(o.target) if o.target else None, o.silent)
    wrong = sum(r == "wrong" for r, *_ in notes)
    if o.json:
        json.dump({"file": o.file, "passed": not wrong, "notes": [dict(zip(("result", "subject", "text"), n)) for n in notes], "media": info}, sys.stdout, indent=2)
        print()
    else:
        for r, s, t in notes:
            say(f"{r:<6}{s}: {t}")
        say(f"{wrong} wrong, {sum(r == 'look' for r, *_ in notes)} to look at. Not measured: whether the words are right, the sound is good, or the film works.")
    return 1 if wrong else 0
