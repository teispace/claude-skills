"""The beat grid. beats.json is the only place where times are written; every other tool reads it.

Times are whole frames. A beat must be a whole number of frames, so a cut can land exactly on it.
"""

import argparse
import re
from pathlib import Path

from .core import StudioError, parse_size, read_json, resolve, say, video_dir, write_json, write_text

NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
ENGINES = ("html", "blender", "footage", "command")
TEMPLATES = Path(__file__).resolve().parents[2] / "assets" / "templates"


def beat_frames(fps, bpm):
    exact = fps * 60 / bpm
    if abs(exact - round(exact)) > 1e-6 or exact < 1:
        near = sorted({fps * 60 / n for n in range(max(1, int(exact) - 2), int(exact) + 4)}, key=lambda b: abs(b - bpm))[:3]
        raise StudioError(f"At {fps} fps, {bpm:g} bpm gives {exact:.2f} frames a beat. A beat must be a whole number of "
                          f"frames. Nearest that work: {', '.join(f'{b:g}' for b in near)} bpm.")
    return round(exact)


def new_grid(fps, bpm, seconds):
    if fps < 1 or bpm <= 0 or seconds <= 0:
        raise StudioError("fps, bpm and seconds must be more than zero.")
    beat = beat_frames(fps, bpm)
    return {"fps": fps, "bpm": bpm, "beat_frames": beat, "length": max(1, round(seconds * fps / beat)) * beat,
            "shapes": {}, "scenes": [], "words": [], "voice": [], "sounds": [], "music": None}


def load(video):
    grid = read_json(video / "beats.json")
    for key, kind in (("fps", int), ("length", int), ("scenes", list)):
        if not isinstance(grid.get(key), kind):
            raise StudioError(f"beats.json needs `{key}` as {'a whole number' if kind is int else 'a list'}.")
    for s in grid["scenes"]:
        missing = {"name", "in", "out"} - set(s)
        if missing:
            raise StudioError(f"Scene {s.get('name', '?')} in beats.json has no {', '.join(sorted(missing))}.")
        if not NAME.fullmatch(str(s["name"])):
            raise StudioError(f"Scene name '{s['name']}': use small letters, digits, - and _.")
        if not (isinstance(s["in"], int) and isinstance(s["out"], int) and 0 <= s["in"] < s["out"]):
            raise StudioError(f"Scene {s['name']}: `in` and `out` must be whole frames, with in before out.")
    return grid


def size_of(grid, shape=None, size=None):
    if size:
        return parse_size(size)
    shapes = grid.get("shapes") or {}
    if not shapes:
        return 1920, 1080
    key = shape or next(iter(shapes))
    if key not in shapes:
        raise StudioError(f"No shape {key} in beats.json. It has {', '.join(shapes)}.")
    return shapes[key]["width"], shapes[key]["height"]


def reading_seconds(text):
    """The shortest time a line can be read in: about 3 words a second, plus the moment to find it."""
    # Scripts without spaces are counted by characters.
    words = max(len(text.split()), len(text) / 7)
    return 0.4 + words / 3


def problems(grid, video):
    """(errors, warnings) as lists of sentences."""
    errors, warnings = [], []
    fps, beat, length = grid["fps"], grid.get("beat_frames"), grid["length"]
    if grid.get("bpm"):
        try:
            right = beat_frames(fps, grid["bpm"])
            if beat != right:
                errors.append(f"beat_frames is {beat}, but {grid['bpm']:g} bpm at {fps} fps is {right}.")
        except StudioError as e:
            errors.append(str(e))
    main = sorted((s for s in grid["scenes"] if not s.get("layer")), key=lambda s: s["in"])
    if not grid["scenes"]:
        warnings.append("No scenes yet.")
    names = [s["name"] for s in grid["scenes"]]
    for n in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"Two scenes are called {n}.")
    at = 0
    for s in main:
        if s["in"] > at:
            errors.append(f"Nothing on screen from frame {at} to {s['in']}, before {s['name']}.")
        elif s["in"] < at:
            errors.append(f"{s['name']} starts at {s['in']}, before the scene in front of it ends at {at}. "
                          "Scenes cannot overlap; put a shared move in one of them, or mark one `layer: true`.")
        at = max(at, s["out"])
        if beat and s["in"] % beat:
            warnings.append(f"{s['name']} starts at frame {s['in']}, {s['in'] % beat} frames after a beat.")
    if main and at != length:
        errors.append(f"The scenes end at frame {at}, the film at {length}.")
    for s in grid["scenes"]:
        if s["out"] > length:
            errors.append(f"{s['name']} runs past the end.")
        if s.get("engine", "html") not in ENGINES:
            errors.append(f"{s['name']}: engine '{s['engine']}' is not one of {', '.join(ENGINES)}.")
        elif s.get("source"):
            try:
                resolve(s["source"], video)
            except StudioError as e:
                warnings.append(str(e))
    for w in grid.get("words") or []:
        if not {"text", "in", "out"} <= set(w):
            errors.append(f"Words need text, in and out: {w}")
            continue
        long, need = (w["out"] - w["in"]) / fps, reading_seconds(w["text"])
        if w["out"] > length or w["in"] < 0:
            errors.append(f"\"{w['text']}\" is outside the film.")
        if long < need:
            warnings.append(f"\"{w['text']}\" is up for {long:.1f} s and needs about {need:.1f} s to read.")
    for kind in ("sounds", "voice"):
        for s in grid.get(kind) or []:
            if not {"file", "at"} <= set(s):
                errors.append(f"{kind} need file and at: {s}")
                continue
            if not 0 <= s["at"] < length:
                errors.append(f"{s['file']} starts outside the film (frame {s['at']}).")
            try:
                resolve(s["file"], video)
            except StudioError as e:
                warnings.append(str(e))
    if grid.get("music") and grid["music"].get("file"):
        try:
            resolve(grid["music"]["file"], video)
        except StudioError as e:
            warnings.append(str(e))
    return errors, warnings


def show(grid):
    fps, beat = grid["fps"], grid.get("beat_frames") or grid["fps"]
    say(f"{grid['length']} frames, {grid['length'] / fps:g} s, {fps} fps, {grid.get('bpm') or '?'} bpm, {beat} frames a beat")
    say(f"{'scene':<18}{'in':>7}{'out':>7}{'time':>9}{'beats':>7}  engine")
    for s in sorted(grid["scenes"], key=lambda s: s["in"]):
        say(f"{s['name']:<18}{s['in']:>7}{s['out']:>7}{s['in'] / fps:>8.2f}s{(s['out'] - s['in']) / beat:>7g}  "
            f"{s.get('engine', 'html')}{' (layer)' if s.get('layer') else ''}")
    for w in grid.get("words") or []:
        say(f"  {w['in']:>6}-{w['out']:<6} \"{w['text']}\"")


def add_scene(video, grid, o):
    if any(s["name"] == o.name for s in grid["scenes"]):
        raise StudioError(f"There is a scene {o.name} already.")
    if not NAME.fullmatch(o.name):
        raise StudioError(f"Scene name '{o.name}': use small letters, digits, - and _.")
    main = [s for s in grid["scenes"] if not s.get("layer")]
    beat = grid["beat_frames"]
    start = round(o.start * beat) if o.start is not None else max([s["out"] for s in main], default=0)
    scene = {"name": o.name, "in": start, "out": start + round(o.beats * beat), "engine": o.engine}
    if o.layer:
        scene["layer"] = True
    folder = video / "scenes" / o.name
    if o.engine in ("html", "blender"):
        file = {"html": "index.html", "blender": "scene.py"}[o.engine]
        scene["source"] = f"scenes/{o.name}/{file}"
        if not (folder / file).exists():
            folder.mkdir(parents=True, exist_ok=True)
            text = (TEMPLATES / ("scene.html" if o.engine == "html" else "scene.py")).read_text(encoding="utf-8")
            write_text(folder / file, text.replace(" background: #14161a;", "") if o.layer else text)
    elif o.engine == "footage":
        if not o.source:
            raise StudioError("A footage scene needs --source FILE.")
        scene.update(source=o.source, start=o.source_start)
    else:
        scene["command"] = ["your-program", "--out", "{out}/f%05d.png", "--size", "{width}x{height}", "--frames", "{count}"]
    grid["scenes"].append(scene)
    write_json(video / "beats.json", grid)
    say(f"{o.name}: frames {scene['in']} to {scene['out']}" + (f", {scene['source']}" if scene.get("source") else ""))


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py beats", description="Make, change and check the beat grid.")
    a.add_argument("--video", help="video name or folder (default: found from the current folder)")
    sub = a.add_subparsers(dest="do", required=True)
    sub.add_parser("show", help="print the grid")
    sub.add_parser("check", help="gaps, overlaps, scenes off the beat, words too short to read, missing files")
    s = sub.add_parser("scene", help="add a scene after the last one, with a starting file")
    s.add_argument("name")
    s.add_argument("--beats", type=float, required=True)
    s.add_argument("--start", type=float, help="start on this beat instead of after the last scene")
    s.add_argument("--engine", choices=ENGINES, default="html")
    s.add_argument("--layer", action="store_true", help="drawn over the other scenes; its background is transparent")
    s.add_argument("--source", help="for footage: the clip")
    s.add_argument("--source-start", type=float, default=0, help="for footage: seconds into the clip")
    w = sub.add_parser("words", help="put words on screen at a beat")
    w.add_argument("text")
    w.add_argument("--start", type=float, required=True, help="beat")
    w.add_argument("--beats", type=float, required=True)
    n = sub.add_parser("sound", help="put a sound on a beat")
    n.add_argument("file")
    n.add_argument("--start", type=float, required=True, help="beat")
    n.add_argument("--gain", type=float, default=0, help="dB")
    sub.add_parser("end", help="set the length of the film to the end of the last scene")
    o = a.parse_args(argv)
    video = video_dir(o.video)
    grid = load(video)
    if o.do == "show":
        show(grid)
    elif o.do == "scene":
        add_scene(video, grid, o)
    elif o.do in ("words", "sound", "end"):
        beat = grid["beat_frames"]
        if o.do == "words":
            grid.setdefault("words", []).append({"text": o.text, "in": round(o.start * beat), "out": round((o.start + o.beats) * beat)})
        elif o.do == "sound":
            grid.setdefault("sounds", []).append({"file": o.file, "at": round(o.start * beat), "gain": o.gain})
        else:
            grid["length"] = max([s["out"] for s in grid["scenes"]], default=grid["length"])
        write_json(video / "beats.json", grid)
        say("Saved.")
    else:
        errors, warnings = problems(grid, video)
        for text in errors:
            say("wrong:", text)
        for text in warnings:
            say("look:", text)
        say(f"{len(errors)} wrong, {len(warnings)} to look at.")
        return 1 if errors else 0
    return 0
