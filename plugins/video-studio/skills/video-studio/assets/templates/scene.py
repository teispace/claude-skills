"""A Blender scene. Render it with `studio.py render`; replace everything between the two marks."""

import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import studio_blender as studio  # noqa: E402

job = studio.job()
scene = studio.empty()
studio.use_eevee(scene)

# --- replace from here ---
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.028, 1)


def material(name, colour, roughness, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return m


bpy.ops.mesh.primitive_plane_add(size=40)
bpy.context.object.data.materials.append(material("floor", (0.05, 0.055, 0.065), 0.55))
bpy.ops.mesh.primitive_cube_add(size=1.6, location=(0, 0, 0.8))
box = bpy.context.object
bevel = box.modifiers.new("soft edges", "BEVEL")  # real things have no perfectly sharp edges
bevel.width, bevel.segments = 0.08, 5
box.data.materials.append(material("box", (0.75, 0.32, 0.12), 0.35))

for place, power, size in (((4, -3, 5), 500, 3), ((-5, -2, 3), 120, 5), ((0, 5, 4), 300, 2)):
    light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    light.data.energy, light.data.size = power, size
    light.location = place
    scene.collection.objects.link(light)
    aim = light.constraints.new("TRACK_TO")
    aim.target = box

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 55
camera.constraints.new("TRACK_TO").target = box
tall = job["height"] > job["width"]


def on_frame(frame, seconds):
    turn = math.radians(-60 + 6 * seconds)
    distance = 13 if tall else 8
    camera.location = (math.cos(turn) * distance, math.sin(turn) * distance, 3.2)
# --- to here ---


studio.render(job, on_frame)
