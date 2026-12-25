"""The register of everything that was not made for this film. One row a file, checked against the folders."""

import argparse
import csv
from datetime import date
from pathlib import Path

from .core import AUDIO_EXT, IMAGE_EXT, VIDEO_EXT, StudioError, project_root, say

FIELDS = ["file", "kind", "made_by", "source", "licence", "may_use_commercially", "credit_needed", "date", "notes"]
NEED = ("made_by", "source", "licence", "may_use_commercially")
WATCHED = ("broll", "audio", "assets", "samples")
FONTS = {".ttf", ".otf", ".woff", ".woff2"}
MODELS = {".glb", ".gltf", ".blend", ".fbx", ".obj", ".usdz", ".hdr"}


def read(root):
    path = root / "licences.csv"
    if not path.is_file():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (r.get(k) or "").strip() for k in FIELDS} for r in csv.DictReader(f)]


def write(root, rows):
    with open(root / "licences.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def record(path, **values):
    """Adds or replaces the row of a file inside a project. False when the file is not in one."""
    root = project_root(Path(path).resolve().parent)
    if not root:
        return False
    name = Path(path).resolve().relative_to(root).as_posix()
    row = {k: values.get(k, "") for k in FIELDS} | {"file": name, "date": date.today().isoformat()}
    write(root, [r for r in read(root) if r["file"] != name] + [row])
    return True


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py licences", description="The register of every clip, font, sound and picture. "
                                "A file no row names is a file nobody may be allowed to use.")
    sub = a.add_subparsers(dest="do", required=True)
    n = sub.add_parser("add", help="add or change a row")
    n.add_argument("file")
    n.add_argument("--by", required=True, dest="made_by", help="who made it, or the model for AI work")
    n.add_argument("--source", required=True, help="address, or 'own work'")
    n.add_argument("--licence", required=True)
    n.add_argument("--commercial", required=True, choices=("yes", "no", "ask"), dest="may_use_commercially")
    n.add_argument("--credit", default="", dest="credit_needed", help="the credit line it asks for")
    n.add_argument("--kind", default="")
    n.add_argument("--notes", default="", help="for AI work: the prompt and the plan it was made on")
    sub.add_parser("check", help="files with no row, rows with gaps or no file")
    sub.add_parser("credits", help="print the credit lines the film needs")
    o = a.parse_args(argv)
    root = project_root()
    if not root:
        raise StudioError("Not inside a project.")
    rows = read(root)
    if o.do == "add":
        p = Path(o.file).resolve()
        if not p.is_file():
            raise StudioError(f"{o.file} does not exist.")
        try:
            name = p.relative_to(root).as_posix()
        except ValueError:
            raise StudioError(f"{o.file} is outside the project. Copy it in first, so the project is complete.")
        record(p, **{k: getattr(o, k, "") for k in FIELDS})
        say(f"{name}: {o.licence}")
        return 0
    if o.do == "credits":
        lines = sorted({r["credit_needed"] for r in rows if r["credit_needed"] and r["credit_needed"].lower() not in ("no", "none", "-")})
        say("\n".join(lines) or "No credits are asked for.")
        return 0
    named = {r["file"] for r in rows}
    files = sorted(p.relative_to(root).as_posix() for d in WATCHED for p in (root / d).rglob("*")
                   if p.suffix.lower() in VIDEO_EXT | AUDIO_EXT | IMAGE_EXT | FONTS | MODELS and "studies" not in p.parts and "_catalog" not in p.parts)
    bad = [f"no row: {f}" for f in files if f not in named]
    for r in rows:
        gaps = [k for k in NEED if not r[k]]
        if gaps:
            bad.append(f"{r['file']}: {', '.join(gaps)} not filled in")
        if not (root / r["file"]).is_file():
            bad.append(f"{r['file']}: the file is not there")
        if r["may_use_commercially"] in ("no", "ask") and not r["file"].startswith("samples/"):
            bad.append(f"{r['file']}: commercial use is '{r['may_use_commercially']}'")
    for b in bad:
        say(b)
    say(f"{len(files)} files, {len(rows)} rows, {len(bad)} to settle.")
    return 1 if bad else 0
