"""Scenes to frames, and frames to a film. Finished frames are kept, so a stopped render carries on."""

import argparse
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

from .beats import load, problems, size_of
from .core import StudioError, encode, find_tool, probe, project_root, read_json, resolve, run, say, temp_output, video_dir, warn, write_json

HTML = Path(__file__).resolve().parents[1] / "render_html.mjs"
BLENDER_CHUNK = 60  # frames before Blender starts afresh, so its memory use stays level


def frames_dir(video, scene, size):
    return video / "work" / "frames" / f"{size[0]}x{size[1]}" / scene["name"]


def source_mark(scene, video, grid):
    """A fingerprint of everything a scene is drawn from. When it changes, old frames are wrong."""
    h = hashlib.sha256()
    settings = {k: v for k, v in scene.items() if k not in ("in", "out")}
    words = [w for w in grid.get("words") or [] if w["in"] < scene["out"] and w["out"] > scene["in"]]
    words = [{**w, "in": w["in"] - scene["in"], "out": w["out"] - scene["in"]} for w in words]
    h.update(json.dumps([settings, words, grid["fps"], grid.get("beat_frames"), scene["out"] - scene["in"]], sort_keys=True).encode())
    files = []
    if scene.get("engine") == "footage":
        s = resolve(scene["source"], video).stat()
        h.update(f"{s.st_size} {s.st_mtime_ns}".encode())
    else:
        for folder in (video / "scenes" / scene["name"], video / "scenes" / "_lib"):
            files += [p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    for p in sorted(files):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def job_for(scene, video, grid, size, frames, out, draft):
    return {
        "width": size[0], "height": size[1], "fps": grid["fps"], "beat_frames": grid.get("beat_frames"), "count": scene["out"] - scene["in"],
        "frames": frames, "out": str(out), "transparent": bool(scene.get("layer") or scene.get("transparent")), "draft": draft,
    }


def scene_data(scene, grid, job):
    """What the page sees as window.studio. Times are frames from the start of the scene."""
    def near(items):
        return [{**w, "in": w["in"] - scene["in"], "out": w["out"] - scene["in"]}
                              for w in items or [] if w["in"] < scene["out"] and w["out"] > scene["in"]]
    return {"scene": scene["name"], "fps": grid["fps"], "beat_frames": grid.get("beat_frames"), "frames": job["count"], "start": scene["in"],
            "width": job["width"], "height": job["height"], "words": near(grid.get("words")), "draft": job["draft"]}


def stream(cmd, keep):
    """Runs a long program, showing only the lines worth seeing."""
    tail = []
    with subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as p:
        try:
            for line in p.stdout:
                tail = (tail + [line.rstrip()])[-25:]
                if keep(line):
                    say(line.rstrip())
        except KeyboardInterrupt:
            p.terminate()
            raise
    if p.returncode:
        raise StudioError("\n".join(tail).strip() or f"{cmd[0]} failed ({p.returncode})")


def draw_html(scene, video, grid, job, workers):
    page = resolve(scene.get("source") or f"scenes/{scene['name']}/index.html", video)
    file = Path(job["out"]) / "job.json"
    root = project_root(video) or video
    write_json(file, {**job, "chrome": find_tool("chrome", True), "root": str(root), "page": str(page), "workers": workers, "data": scene_data(scene, grid, job)})
    try:
        stream([find_tool("node", True), HTML, file], lambda s: s.startswith("  "))
    finally:
        file.unlink(missing_ok=True)


def draw_blender(scene, video, grid, job, workers):
    source = resolve(scene.get("source") or f"scenes/{scene['name']}/scene.py", video)
    file = Path(job["out"]) / "job.json"
    frames = job["frames"]
    try:
        for i in range(0, len(frames), BLENDER_CHUNK):
            part = frames[i:i + BLENDER_CHUNK]
            write_json(file, {**job, "frames": part})
            stream([find_tool("blender", True), "-b", "--factory-startup", "--python-exit-code", "1", "--python", source, "--", file], lambda s: False)
            say(f"  {i + len(part)} of {len(frames)}")
    finally:
        file.unlink(missing_ok=True)


def fit_filter(size, fit="fill", x=0.5, y=0.5):
    """Scales a picture into a size: `fill` crops around x, y (0 to 1); `pad` adds bars; `blur` fills them with the picture."""
    w, h = size
    if fit == "fill":
        return f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y},setsar=1"
    if fit == "pad":
        return f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad={w}:{h}:-1:-1,setsar=1"
    if fit == "blur":
        return (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur={min(24, min(w, h) // 5)}:3,eq=brightness=-0.12[back];"
                f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[front];[back][front]overlay=(W-w)/2:(H-h)/2,setsar=1")
    raise StudioError(f"fit '{fit}' is not fill, pad or blur.")


def draw_footage(scene, video, grid, job, workers):
    clip = resolve(scene["source"], video)
    start, speed = float(scene.get("start") or 0), float(scene.get("speed") or 1)
    need = job["count"] / grid["fps"] * speed
    have = (probe(clip)["duration"] or 0) - start
    if have + 0.5 / grid["fps"] < need:
        raise StudioError(f"{scene['name']} needs {need:.2f} s from {start:g} s of {clip.name}, which has only {max(have, 0):.2f} s left.")
    first, last = job["frames"][0], job["frames"][-1]
    fit = fit_filter((job["width"], job["height"]), scene.get("fit", "fill"), scene.get("x", 0.5), scene.get("y", 0.5))
    chain = f"setpts=(PTS-STARTPTS)/{speed},fps={grid['fps']},trim=start_frame={first}:end_frame={last + 1},{fit}"
    encode("-ss", f"{start:.4f}", "-i", clip, "-filter_complex", f"[0:v:0]{chain}[v]", "-map", "[v]", "-start_number", str(first),
           "-fps_mode", "passthrough", Path(job["out"]) / "f%05d.png")


def draw_command(scene, video, grid, job, workers):
    values = {"out": job["out"], "width": job["width"], "height": job["height"], "fps": job["fps"], "count": job["count"]}
    if not isinstance(scene.get("command"), list):
        raise StudioError(f"{scene['name']}: `command` must be a list of words, the program first.")
    cmd = []
    for word in scene["command"]:
        for k, v in values.items():
            word = str(word).replace("{" + k + "}", str(v))
        cmd.append(word)
    run(cmd, cwd=video / "scenes" / scene["name"] if (video / "scenes" / scene["name"]).is_dir() else video)


DRAW = {"html": draw_html, "blender": draw_blender, "footage": draw_footage, "command": draw_command}


def draw_scene(scene, video, grid, size, workers=2, draft=False, only=None, keep=False):
    """Renders the frames that are missing. Returns how many were drawn."""
    out = frames_dir(video, scene, size)
    out.mkdir(parents=True, exist_ok=True)
    mark, note = source_mark(scene, video, grid), out / "source.json"
    old = read_json(note) if note.exists() else {}
    if old and (old.get("mark") != mark or old.get("draft") != draft) and not keep:
        stale = list(out.glob("f*.png"))
        if stale:
            say(f"{scene['name']}: changed since the last render, drawing it again")
        for p in stale:
            p.unlink()
    write_json(note, {"mark": mark, "draft": draft})
    count = scene["out"] - scene["in"]
    wanted = only if only is not None else range(count)
    frames = [f for f in wanted if 0 <= f < count and not (out / f"f{f:05d}.png").exists()]
    if not frames:
        return 0
    engine = scene.get("engine", "html")
    if engine not in DRAW:
        raise StudioError(f"{scene['name']}: no engine '{engine}'.")
    say(f"{scene['name']}: {len(frames)} frames with {engine}")
    began = time.time()
    try:
        DRAW[engine](scene, video, grid, job_for(scene, video, grid, size, frames, out, draft), workers)
    except StudioError as e:
        raise StudioError(f"scene {scene['name']}: {e}")
    lost = [f for f in frames if not (out / f"f{f:05d}.png").exists()]
    if lost:
        raise StudioError(f"scene {scene['name']}: {len(lost)} frames were not made, the first is {lost[0]}.")
    say(f"  {(time.time() - began) / len(frames):.2f} s a frame")
    return len(frames)


COLOUR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
TO_709 = "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"


def join(video, grid, size, out, grain=0, crf=16, audio=None):
    """All scenes in order, layers on top, tagged BT.709."""
    fps = grid["fps"]
    scenes = sorted(grid["scenes"], key=lambda s: (bool(s.get("layer")), s["in"]))
    args, graph, main, layers = [], [], [], []
    for i, s in enumerate(scenes):
        args += ["-framerate", str(fps), "-start_number", "0", "-t", f"{(s['out'] - s['in']) / fps:.6f}", "-i", frames_dir(video, s, size) / "f%05d.png"]
        if s.get("layer"):
            graph.append(f"[{i}:v]format=rgba,setpts=PTS-STARTPTS+{s['in']}/{fps}/TB[s{i}]")
            layers.append((i, s))
        else:
            graph.append(f"[{i}:v]format=gbrp,setsar=1[s{i}]")
            main.append(f"[s{i}]")
    if not main:
        raise StudioError("There are only layers and no scenes under them.")
    graph.append(f"{''.join(main)}concat=n={len(main)}:v=1:a=0[base]")
    last = "base"
    for i, s in layers:
        graph.append(f"[{last}][s{i}]overlay=format=gbrp:eof_action=pass:enable='between(n,{s['in']},{s['out'] - 1})'[o{i}]")
        last = f"o{i}"
    graph.append(f"[{last}]{TO_709}{f',noise=alls={grain}:allf=t' if grain else ''}[v]")
    sound = ["-i", audio, "-map", f"{len(scenes)}:a:0", "-c:a", "aac", "-b:a", "320k", "-ar", "48000"] if audio else []
    part = temp_output(out)
    encode(*args, *sound[:2], "-filter_complex", ";".join(graph), "-map", "[v]", *sound[2:], "-r", str(fps), "-frames:v", str(grid["length"]),
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-profile:v", "high", "-bf", "2", "-g", str(fps // 2 or 1), *COLOUR,
           "-movflags", "+faststart", part)
    part.replace(out)


def main(_, argv):
    a = argparse.ArgumentParser(prog="studio.py render", description="Render the scenes in beats.json and join them. "
                                "Frames that are done stay done; a scene is drawn again only when its files change.")
    a.add_argument("video", nargs="?", help="video name or folder")
    a.add_argument("--scene", action="append", help="only this scene (can be repeated); nothing is joined")
    a.add_argument("--shape", help="16:9, 9:16 and so on, from beats.json (default: the first)")
    a.add_argument("--size", help="another size, such as 640x360 for a quick look")
    a.add_argument("--draft", action="store_true", help="half size; scenes can also read `draft` to do less")
    a.add_argument("--still", type=int, nargs="+", metavar="FRAME", help="only these frames of the film, as pictures in review/")
    a.add_argument("--workers", type=int, default=3, help="browser pages at once (see `doctor`)")
    a.add_argument("--keep", action="store_true", help="keep old frames even though the scene's files changed")
    a.add_argument("--audio", help="sound to put in the joined film (default: work/mix.wav if it is there)")
    a.add_argument("--grain", type=int, default=0, help="film grain, 0 to 20; also hides banding")
    a.add_argument("-o", "--out", help="joined film (default: review/NAME-SIZE.mp4)")
    o = a.parse_args(argv)
    video = video_dir(o.video)
    grid = load(video)
    if not grid["scenes"]:
        raise StudioError("beats.json has no scenes. Add one with `studio.py beats scene NAME --beats 8`.")
    size = size_of(grid, o.shape, o.size)
    if o.draft:
        size = tuple(max(2, n // 2 // 2 * 2) for n in size)
    options = dict(workers=max(1, o.workers), draft=o.draft, keep=o.keep)
    if o.still:
        for f in o.still:
            hit = [s for s in grid["scenes"] if s["in"] <= f < s["out"] and not s.get("layer")]
            if not hit:
                raise StudioError(f"No scene at frame {f}.")
            s = hit[0]
            draw_scene(s, video, grid, size, only=[f - s["in"]], **options)
            to = video / "review" / f"still-{f:05d}-{size[0]}x{size[1]}.png"
            to.parent.mkdir(exist_ok=True)
            shutil.copyfile(frames_dir(video, s, size) / f"f{f - s['in']:05d}.png", to)
            say(to)
        return
    chosen = grid["scenes"]
    if o.scene:
        unknown = set(o.scene) - {s["name"] for s in chosen}
        if unknown:
            raise StudioError(f"No scene {', '.join(sorted(unknown))}.")
        chosen = [s for s in chosen if s["name"] in o.scene]
    else:
        errors, _w = problems(grid, video)
        if errors:
            raise StudioError("beats.json needs mending first:\n  " + "\n  ".join(errors))
    drawn = sum(draw_scene(s, video, grid, size, **options) for s in chosen)
    say(f"{drawn} frames drawn, {sum(s['out'] - s['in'] for s in chosen) - drawn} kept.")
    if o.scene:
        return
    audio = Path(o.audio) if o.audio else video / "work" / "mix.wav"
    if o.audio and not audio.is_file():
        raise StudioError(f"{audio} does not exist.")
    if not audio.is_file():
        warn("No sound yet. `studio.py mix` makes it.")
        audio = None
    out = Path(o.out) if o.out else video / "review" / f"{video.name}-{size[0]}x{size[1]}{'-draft' if o.draft else ''}.mp4"
    join(video, grid, size, out, grain=o.grain, audio=audio)
    say(f"Film: {out}")
