"""The project folder: one shared library of material, many videos."""

import argparse
import re
import shutil
from datetime import date
from pathlib import Path

from .beats import new_grid
from .core import PROJECT_FILE, StudioError, project_root, read_json, say, video_dir, write_json, write_text

ASSETS = Path(__file__).resolve().parents[2] / "assets"
LIBRARY = {
    "brand": "Logos, fonts, colours and the words the brand uses. The real files, not screenshots.",
    "samples": "Videos to learn from. Studied, never cut into the result.",
    "samples/studies": "What `studio.py study` found, one folder a sample.",
    "raw": "Camera and screen recordings exactly as they came. Never changed, renamed or moved.",
    "broll/shot": "Our own supporting footage.",
    "broll/stock": "Licensed footage. Each file has a row in licences.csv.",
    "broll/generated": "Footage and pictures made with AI. Each has a row in licences.csv with the model and prompt.",
    "audio/voice": "Recorded or generated voice, one file a line where possible.",
    "audio/music": "Music, with its licence.",
    "audio/effects": "Sound effects.",
    "assets/images": "Photos and drawings.",
    "assets/screens": "Real screenshots and screen captures of the product.",
    "assets/3d": "Models, textures and light maps.",
    "assets/fonts": "Font files with their licences.",
    "research": "Notes and sources, with the date each was read.",
}
VIDEO = {
    "scenes": "One folder a scene, named in beats.json.",
    "captions": "Transcripts and subtitle files, one a language.",
    "review": "Versions to look at, with the notes that came back.",
    "work": "Frames and other files the tools can make again. Safe to delete.",
    "out": "Finished files only.",
}
SHAPES = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "21:9": (2520, 1080)}
IGNORE = """# Large or remade files stay out of git. Keep a second copy of raw/ and broll/ somewhere else.
raw/*
samples/*
!samples/studies/
samples/studies/**/*.jpg
broll/**
videos/*/work/
videos/*/review/*.mp4
videos/*/out/
!**/README.md
.env
.DS_Store
"""


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not s:
        raise StudioError(f"'{name}' has no letters or digits to make a folder name from. Use a Latin name.")
    return s


def template(name, **values):
    text = (ASSETS / "templates" / name).read_text(encoding="utf-8")
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", str(v))
    return text


def folders(base, table):
    for name, why in table.items():
        write_text(base / name / "README.md", f"{why}\n")


def new(argv):
    a = argparse.ArgumentParser(prog="studio.py new", description="Start a project that can hold many videos.")
    a.add_argument("folder")
    a.add_argument("--name", help="title of the project (default: the folder's name)")
    o = a.parse_args(argv)
    base = Path(o.folder)
    if (base / PROJECT_FILE).exists():
        raise StudioError(f"{base} is already a project. Use `studio.py add` for another video.")
    if base.exists() and any(base.iterdir()):
        raise StudioError(f"{base} is not empty. Give a new folder, so nothing of yours is mixed up.")
    title = o.name or base.name
    folders(base, LIBRARY)
    write_json(base / PROJECT_FILE, {"name": title, "created": date.today().isoformat(), "layout": 1})
    write_text(base / "brief.md", template("brief.md", title=title))
    write_text(base / "licences.csv", template("licences.csv"))
    write_text(base / ".gitignore", IGNORE)
    (base / "videos").mkdir()
    say(f"Project '{title}' is in {base}")
    say(f"Next: fill in {base / 'brief.md'}, put material in place, then `studio.py add NAME`.")


def add(argv):
    a = argparse.ArgumentParser(prog="studio.py add", description="Add a video to the project.")
    a.add_argument("name")
    a.add_argument("--project", help="the project folder (default: looked for upwards)")
    a.add_argument("--shape", choices=SHAPES, default="16:9")
    a.add_argument("--also", choices=SHAPES, action="append", default=[], help="a second shape, composed again and not cropped")
    a.add_argument("--fps", type=int, default=30)
    a.add_argument("--bpm", type=float, default=120)
    a.add_argument("--seconds", type=float, default=30)
    o = a.parse_args(argv)
    root = project_root(o.project)
    if not root:
        raise StudioError("Not inside a project. Run `studio.py new FOLDER` first, or give --project.")
    base = root / "videos" / slug(o.name)
    if base.exists():
        raise StudioError(f"{base} exists already.")
    grid = new_grid(o.fps, o.bpm, o.seconds)  # checked before anything is written
    grid["shapes"] = {s: dict(zip(("width", "height"), SHAPES[s])) for s in dict.fromkeys([o.shape, *o.also])}
    folders(base, VIDEO)
    write_json(base / "beats.json", grid)
    write_text(base / "storyboard.md", template("storyboard.md", title=o.name, seconds=f"{grid['length'] / o.fps:g}",
                                                 fps=o.fps, bpm=f"{o.bpm:g}", beat=grid["beat_frames"]))
    shutil.copytree(ASSETS / "lib", base / "scenes" / "_lib")
    say(f"Video '{base.name}' is in {base}: {grid['length'] / o.fps:g} s, {o.fps} fps, {o.bpm:g} bpm, {grid['beat_frames']} frames a beat")


def state(video):
    grid = read_json(video / "beats.json")
    board = (video / "storyboard.md").read_text(encoding="utf-8") if (video / "storyboard.md").exists() else ""
    def names(d, ends):
        return sorted(p.name for p in (video / d).glob("*") if p.suffix in ends) if (video / d).exists() else []
    approved = re.findall(r"^- \[x\] (.+?)\s*$", board, re.M | re.I)
    waiting = re.findall(r"^- \[ \] (.+?)\s*$", board, re.M)
    return {
        "video": video.name, "seconds": round(grid["length"] / grid["fps"], 2), "scenes": len(grid.get("scenes", [])),
        "words": len(grid.get("words", [])), "sounds": len(grid.get("sounds", [])), "approved": approved, "waiting": waiting,
        "review": names("review", {".mp4", ".mov"}), "out": names("out", {".mp4", ".mov", ".webm"}),
    }


def status(argv):
    a = argparse.ArgumentParser(prog="studio.py status", description="What each video still needs.")
    a.add_argument("video", nargs="?")
    o = a.parse_args(argv)
    if o.video:
        videos = [video_dir(o.video)]
    else:
        root = project_root()
        if not root:
            raise StudioError("Not inside a project.")
        videos = sorted(p.parent for p in root.glob("videos/*/beats.json"))
        if not videos:
            say("No videos yet. Run `studio.py add NAME`.")
    for v in videos:
        s = state(v)
        say(f"{s['video']}: {s['seconds']:g} s, {s['scenes']} scenes, {s['words']} words on screen, {s['sounds']} sounds")
        say(f"  approved: {', '.join(s['approved']) or 'nothing yet'}")
        if s["waiting"]:
            say(f"  waiting:  {', '.join(s['waiting'])}")
        say(f"  review: {', '.join(s['review']) or 'empty'}   out: {', '.join(s['out']) or 'empty'}")


def main(name, argv):
    return {"new": new, "add": add, "status": status}[name](argv)
