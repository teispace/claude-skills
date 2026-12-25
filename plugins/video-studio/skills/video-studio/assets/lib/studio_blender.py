"""Renders the frames `studio.py render` asks for. Import it at the end of a Blender scene file:

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
    import studio_blender as studio

    job = studio.job()          # width, height, fps, frames, beat_frames, transparent, draft
    ...build the scene...
    studio.render(job)          # or studio.render(job, on_frame=function)
"""

import json
import os
import sys

import bpy


def job():
    """What to render. Opened by hand in Blender, gives a small default."""
    if "--" in sys.argv:
        with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as f:
            return json.load(f)
    return {"width": 1280, "height": 720, "fps": 30, "beat_frames": 15, "count": 120, "frames": [], "out": None,
            "transparent": False, "draft": True}


def empty():
    """Removes everything, so a scene file never depends on the starting file."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if bpy.context.scene.world is None:
        bpy.context.scene.world = bpy.data.worlds.new("World")
    return bpy.context.scene


def use_eevee(scene):
    """EEVEE's internal name has changed between versions."""
    names = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = next((n for n in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if n in names), scene.render.engine)


def use_cycles(scene, samples=128):
    """Cycles on the graphics card where there is one."""
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        devices = [d for d in prefs.devices if d.type == kind]
        if devices:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return kind
    return "CPU"


def render(job, on_frame=None):
    """Writes each frame as fNNNNN.png. on_frame(frame, seconds) can place things before each one."""
    scene = bpy.context.scene
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = job["width"], job["height"], 100
    r.fps, r.fps_base = job["fps"], 1
    r.film_transparent = bool(job.get("transparent"))
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if job.get("transparent") else "RGB"
    r.image_settings.compression = 15
    r.use_persistent_data = True
    scene.frame_start, scene.frame_end = 0, max(0, job.get("count", 1) - 1)
    for frame in job["frames"]:
        scene.frame_set(frame)
        if on_frame:
            on_frame(frame, frame / job["fps"])
        final = os.path.join(job["out"], f"f{frame:05d}.png")
        r.filepath = final + ".part.png"
        bpy.ops.render.render(write_still=True)
        os.replace(r.filepath, final)
        print(f"studio: frame {frame}", flush=True)
