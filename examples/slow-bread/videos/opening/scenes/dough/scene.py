"""A ball of dough drops on a board. Flour jumps, slows down and hangs. The room goes dark around the ball."""

import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import studio_blender as studio  # noqa: E402

job = studio.job()
scene = studio.empty()
studio.use_eevee(scene)
scene.render.use_motion_blur = True
beat = job["beat_frames"] / job["fps"]
LAND, DARK = 1 * beat, 4 * beat
tall = job["height"] > job["width"]

world = scene.world
world.use_nodes = True
sky = world.node_tree.nodes["Background"].inputs[0]


def material(name, colour, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    return m, shader


def smooth(x):
    x = max(0, min(1, x))
    return x * x * x * (x * (6 * x - 15) + 10)


# The board: grain from stretched noise, and a dimmer that takes it into the dark.
board, shader = material("board", (0.3, 0.16, 0.07), 0.6)
nodes, links = board.node_tree.nodes, board.node_tree.links
place = nodes.new("ShaderNodeTexCoord")
stretch = nodes.new("ShaderNodeMapping")
stretch.inputs["Scale"].default_value = (0.35, 5, 1)
grain = nodes.new("ShaderNodeTexNoise")
grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value = 2.2, 8
colours = nodes.new("ShaderNodeValToRGB")
colours.color_ramp.elements[0].position, colours.color_ramp.elements[0].color = 0.35, (0.11, 0.048, 0.02, 1)
colours.color_ramp.elements[1].position, colours.color_ramp.elements[1].color = 0.7, (0.36, 0.19, 0.085, 1)
dim = nodes.new("ShaderNodeVectorMath")
dim.operation = "SCALE"
links.new(place.outputs["Object"], stretch.inputs["Vector"])
links.new(stretch.outputs["Vector"], grain.inputs["Vector"])
links.new(grain.outputs[0], colours.inputs[0])
links.new(colours.outputs["Color"], dim.inputs[0])
links.new(dim.outputs[0], shader.inputs["Base Color"])
bpy.ops.mesh.primitive_plane_add(size=600)  # so large that its edge is never seen
bpy.context.object.data.materials.append(board)

# The dough: a soft ball, not quite round, with a dusting of flour in its surface.
dough, shader = material("dough", (0.8, 0.66, 0.46), 0.65)
shader.inputs["Subsurface Weight"].default_value = 0.15
bump = dough.node_tree.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, 0.05
lumps = dough.node_tree.nodes.new("ShaderNodeTexNoise")
lumps.inputs["Scale"].default_value, lumps.inputs["Detail"].default_value = 5.0, 9
dough.node_tree.links.new(lumps.outputs[0], bump.inputs["Height"])
dough.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
patches = dough.node_tree.nodes.new("ShaderNodeTexNoise")  # where the flour stuck
patches.inputs["Scale"].default_value, patches.inputs["Detail"].default_value = 1.6, 12
dusted = dough.node_tree.nodes.new("ShaderNodeValToRGB")
dusted.color_ramp.elements[0].position, dusted.color_ramp.elements[0].color = 0.45, (0.66, 0.47, 0.27, 1)
dusted.color_ramp.elements[1].position, dusted.color_ramp.elements[1].color = 0.62, (0.86, 0.78, 0.66, 1)
dough.node_tree.links.new(patches.outputs[0], dusted.inputs[0])
dough.node_tree.links.new(dusted.outputs["Color"], shader.inputs["Base Color"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1)
ball = bpy.context.object
bpy.ops.object.shade_smooth()
ball.data.materials.append(dough)

# Flour: one small mesh, many copies, each with its own throw.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.011)
crumb = bpy.context.object
bpy.ops.object.shade_smooth()
flour, shader = material("flour", (0.9, 0.87, 0.8), 0.9)
crumb.data.materials.append(flour)
crumb.hide_render = True
rand = random.Random(4)
grains = []
for _ in range(900):
    copy = bpy.data.objects.new("grain", crumb.data)
    scene.collection.objects.link(copy)
    turn, out, up = rand.uniform(0, math.tau), rand.uniform(0.8, 4.2), rand.uniform(0.6, 4.6)
    size = rand.uniform(0.5, 1.5) ** 1.6
    copy.scale = (size, size, size)
    grains.append((copy, turn, out, up))

lamps = []
for spot, power, size, colour in (((-4, -2.5, 5), 560, 2.5, (1, 0.86, 0.68)), ((5, -3, 3), 70, 5, (0.6, 0.75, 1)), ((2, 6, 4), 420, 3, (0.7, 0.82, 1))):
    light = bpy.data.objects.new("light", bpy.data.lights.new("light", "AREA"))
    light.data.energy, light.data.size, light.data.color = power, size, colour
    light.location = spot
    scene.collection.objects.link(light)
    aim = light.constraints.new("TRACK_TO")
    aim.target = ball
    lamps.append((light, power))

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 50
camera.data.clip_end = 1000  # the board must reach the horizon
look = bpy.data.objects.new("look", None)
look.location = (0, 0, 1)
scene.collection.objects.link(look)
camera.constraints.new("TRACK_TO").target = look
FAR = 9.9 if tall else 12.35


def on_frame(frame, seconds):
    # Falls from just above the frame, meets the board on the beat, squashes, settles.
    after = seconds - LAND
    if after < 0:
        height, squash = 1 + 2.6 * (1 - (seconds / LAND) ** 2), 1.05  # faster and faster, as things fall
    else:
        squash = 1 - 0.2 * math.exp(-7 * after) * math.cos(17 * after)
        height = squash
    ball.location.z = height
    wide = 1 / math.sqrt(squash)
    ball.scale = (wide, wide, squash)

    # Thrown flour slows down in the air and hangs, instead of falling.
    s = max(0, after)
    for copy, turn, out, up in grains:
        go = 1 - math.exp(-2.6 * s)
        copy.location = (math.cos(turn) * (0.9 + out * go), math.sin(turn) * (0.9 + out * go), 0.03 + up * go * (1 - 0.12 * s) if after > 0 else -1)

    night = smooth((seconds - DARK) / (1.9 * beat))
    dim.inputs[3].default_value = 1 - night
    shader_board = board.node_tree.nodes["Principled BSDF"]
    shader_board.inputs["Emission Strength"].default_value = night
    shader_board.inputs["Specular IOR Level"].default_value = 0.4 * (1 - night)
    sky.default_value = (0.003, 0.0022 + 0.0023 * night, 0.0018 + 0.0102 * night, 1)  # dark from the start: a pale sky shows above the horizon
    shader_board.inputs["Emission Color"].default_value = sky.default_value[:]  # the board becomes the night
    lamps[1][0].data.energy = lamps[1][1] * (1 - 0.7 * night)

    # Pulls back and comes down to look straight at the ball.
    move = smooth((seconds - LAND) / (4.8 * beat))
    tilt = math.radians(20 - 14 * move)
    far = FAR * (0.72 + 0.28 * move)
    camera.location = (0, -far * math.cos(tilt), 1 + far * math.sin(tilt))


studio.render(job, on_frame)
