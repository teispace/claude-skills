"""An index of a footage folder, so a hundred clips can be chosen from without opening each one."""

import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .core import AUDIO_EXT, VIDEO_EXT, StudioError, clock, probe, read_json, say, write_json, write_text
from .pixels import contact_sheet


def fingerprint(path):
    """Size plus the first and last megabyte: finds copies without reading whole files."""
    size = path.stat().st_size
    h = hashlib.sha256(str(size).encode())
    with open(path, "rb") as f:
        h.update(f.read(1 << 20))
        if size > 2 << 20:
            f.seek(-(1 << 20), 2)
            h.update(f.read())
    return h.hexdigest()[:16]


def describe(path, folder, old):
    stamp = [path.stat().st_size, int(path.stat().st_mtime)]
    key = path.relative_to(folder).as_posix()
    if old.get(key, {}).get("stamp") == stamp:
        return old[key]
    row = {"file": key, "stamp": stamp, "id": fingerprint(path)}
    try:
        info = probe(path)
    except StudioError as e:
        return {**row, "error": str(e).splitlines()[-1]}
    v, a = info["video"], info["audio"]
    row.update(seconds=round(info["duration"] or 0, 2), sound=bool(a))
    if v:
        row.update(width=v["width"], height=v["height"], fps=v["fps"], codec=v["codec"],
                   shape="tall" if v["height"] > v["width"] else "square" if v["height"] == v["width"] else "wide",
                   variable_rate=not v["constant_rate"], hdr=v["transfer"] in ("smpte2084", "arib-std-b67"))
    return row


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py catalog", description="Index a folder of footage. Run again after adding files; "
                                "only new and changed ones are read.")
    a.add_argument("folder")
    a.add_argument("-o", "--out", help="where to write (default: FOLDER/_catalog)")
    a.add_argument("--no-pictures", action="store_true", help="skip the contact sheets")
    o = a.parse_args(argv)
    folder = Path(o.folder)
    if not folder.is_dir():
        raise StudioError(f"{folder} is not a folder.")
    out = Path(o.out) if o.out else folder / "_catalog"
    files = sorted(p for p in folder.rglob("*") if p.suffix.lower() in VIDEO_EXT | AUDIO_EXT and out not in p.parents)
    if not files:
        raise StudioError(f"No video or sound files in {folder}.")
    index = out / "catalog.json"
    old = {r["file"]: r for r in read_json(index)["files"]} if index.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(lambda p: describe(p, folder, old), files))
    seen = {}
    for r in rows:
        r.pop("copy_of", None)
        if r["id"] in seen:
            r["copy_of"] = seen[r["id"]]
        else:
            seen[r["id"]] = r["file"]
    if not o.no_pictures:
        for r in rows:
            if r.get("width") and not r.get("sheet"):
                name = f"sheets/{r['id']}.jpg"
                step = max(r["seconds"], 0.1) / 6
                contact_sheet(folder / r["file"], [step * (i + 0.5) for i in range(6)], out / name, cols=6, width=1500)
                r["sheet"] = name
    write_json(index, {"folder": str(folder), "files": rows})
    lines = [f"# Footage in {folder.name}", "", f"{len(rows)} files, {clock(sum(r.get('seconds', 0) for r in rows))} in all.", "",
             "| File | Length | Size | Rate | Sound | Notes |", "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        notes = [n for n, on in [("unreadable: " + r.get("error", ""), "error" in r), (f"copy of {r.get('copy_of')}", "copy_of" in r),
                                 ("variable frame rate", r.get("variable_rate")), ("HDR", r.get("hdr"))] if on]
        size = f"{r['width']}x{r['height']}" if r.get("width") else "sound only" if "seconds" in r else "?"
        lines.append(f"| {r['file']} | {clock(r.get('seconds', 0))} | {size} | {r.get('fps', '')} | "
                     f"{'yes' if r.get('sound') else 'no'} | {', '.join(notes)} |")
    write_text(out / "catalog.md", "\n".join(lines) + "\n")
    say(f"{len(rows)} files. Read {out / 'catalog.md'}; one picture a clip is in {out / 'sheets'}.")
