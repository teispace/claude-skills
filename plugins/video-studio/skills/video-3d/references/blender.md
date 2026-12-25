# Blender scenes in Python

Written for Blender 5.3 on 2026-12-25. The frame, `smooth`, noise, camera and copies were run in the example film; `uneven`, the light map and the text were not. Names of nodes and settings change between versions: when one fails, list what exists, as shown in [Finding names](#finding-names).

## Contents

- [Start](#start)
- [Finding names](#finding-names)
- [Materials](#materials)
- [Light](#light)
- [Camera](#camera)
- [Movement](#movement)
- [Text and logos](#text-and-logos)
- [Many copies](#many-copies)
- [Physics](#physics)
- [Importing models](#importing-models)
- [Engine and quality](#engine-and-quality)
- [Colour](#colour)
- [Layers for later](#layers-for-later)

## Start

`studio beats scene NAME --engine blender` writes a full example. The frame around your code is:

```python
job = studio.job()       # width, height, fps, frames, beat_frames, count, transparent, draft
scene = studio.empty()   # nothing from anyone's default file
studio.use_eevee(scene)  # or studio.use_cycles(scene, samples=128)
# build here
studio.render(job, on_frame)
```

`on_frame(frame, seconds)` is called before each frame and can place things directly. That is often simpler than keyframes and always gives the same picture for the same frame.

## Finding names

```python
print([i.name for i in bpy.data.materials["box"].node_tree.nodes["Principled BSDF"].inputs])
print([e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
print([p.identifier for p in scene.eevee.bl_rna.properties])
```

## Materials

One shader does nearly everything: Principled BSDF.

| Material | Base colour | Metallic | Roughness | Also |
| --- | --- | --- | --- | --- |
| Painted wood | Mid tone, a little dull | 0 | 0.45 to 0.6 | Noise in roughness |
| Clay, matte plastic | Any | 0 | 0.5 to 0.7 | |
| Glossy plastic | Any | 0 | 0.15 to 0.3 | |
| Brushed metal | Light grey or gold | 1 | 0.25 to 0.4 | Anisotropic 0.5 |
| Clear glass | White | 0 | 0 to 0.05 | Transmission Weight 1, IOR 1.45 |
| Frosted glass | White | 0 | 0.3 | Transmission Weight 1 |
| Cloth | Any | 0 | 0.9 | Sheen Weight 0.3 |
| Skin, wax, fruit | Any | 0 | 0.4 | Subsurface Weight 0.1 to 0.3 |

Variation makes it believable:

```python
def uneven(material, low=0.3, high=0.55, scale=6):
    nodes, links = material.node_tree.nodes, material.node_tree.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    spread = nodes.new("ShaderNodeMapRange")
    spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = low, high
    links.new(noise.outputs[0], spread.inputs["Value"])
    links.new(spread.outputs["Result"], nodes["Principled BSDF"].inputs["Roughness"])
```

Base colours of real things lie between about 0.03 and 0.8. Pure black and pure white look painted on.

## Light

Large lights give soft shadows, small ones hard. Distance changes both.

| Set-up | How |
| --- | --- |
| Product | Large area light behind and above, white card in front, thin strip at one edge |
| Drama | One light from the side at a third of the height, almost no fill |
| Morning | Warm low sun, cool world |
| Even | A light map of an overcast sky at 0.5, plus one main light |

A light map: an `.hdr` in an Environment Texture on the world. Poly Haven offers many under CC0; note each one in `licences.csv`.

```python
world = scene.world
world.use_nodes = True
sky = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
sky.image = bpy.data.images.load(path)
world.node_tree.links.new(sky.outputs["Color"], world.node_tree.nodes["Background"].inputs["Color"])
```

## Camera

- 50 to 100 mm for products, 35 for rooms, 24 for places.
- Depth of field: `camera.data.dof.use_dof = True`, `focus_object`, `aperture_fstop` 2.8 to 8 at true size.
- Track To an empty rather than to the object, so that the aim can move by itself.
- For tall frames move back or shorten the lens. Do not only change the size: `sensor_fit` decides which side is kept.

```python
def smooth(x):
    x = max(0, min(1, x))
    return x * x * x * (x * (6 * x - 15) + 10)
```

Use `smooth((seconds - start) / length)` for camera moves. Let them last at least two seconds.

## Movement

End on the beat: `beat = job["beat_frames"] / job["fps"]`, start `duration` before it. A settle is a spring: `1 - exp(-8*s) * cos(20*s)`. Turn on `scene.render.use_motion_blur` with a shutter of 0.5 for anything fast.

With keyframes, set the kind of curve for each: the default eases at both ends, which is wrong for things that fall or are thrown.

## Text and logos

```python
curve = bpy.data.curves.new("title", "FONT")
curve.body = "Slow bread"
curve.font = bpy.data.fonts.load(font_path)
curve.extrude, curve.bevel_depth, curve.align_x = 0.05, 0.004, "CENTER"
scene.collection.objects.link(bpy.data.objects.new("title", curve))
```

Blender does not shape Arabic, Devanagari and similar scripts correctly. For those, make an SVG with outlined text in another program and import it. Import a logo from the SVG in `brand/`, never from a trace of a small picture.

## Many copies

Link the same mesh to many objects, or use geometry nodes. A thousand objects with one mesh are cheap; a thousand meshes are not. Take small random turns and sizes from `random.Random(seed)`.

## Physics

Rigid bodies, cloth and fluids run forward from the first frame. Bake, save the `.blend` with its cache in the scene folder, open that in `scene.py` in place of `studio.empty()`, and render from there. For a simple fall and settle, a written formula is quicker and always the same.

## Importing models

`bpy.ops.import_scene.gltf`, `bpy.ops.wm.usd_import`, `bpy.ops.wm.obj_import`. Then check: true size, normals, missing textures, number of polygons. Open unknown `.blend` files with scripts off; they can contain code.

## Engine and quality

| | Draft | Final |
| --- | --- | --- |
| EEVEE | 16 samples | 64 to 128, ray tracing on for shiny things |
| Cycles | 32 with denoiser | 128 to 512 with denoiser, 4 to 8 bounces, more for glass |

Read `job["draft"]` to switch. `studio.use_cycles` picks the graphics card when there is one and returns which kind.

## Colour

`scene.view_settings.view_transform`: "AgX" for photographic pictures, "Standard" when colours must equal the brand's values. With AgX a pure red will not come out as that red. Choose once for the whole film, and compare a still with the brand's colour.

## Layers for later

`"layer": true` in `beats.json` renders with a transparent background, to lie over footage or HTML. To let an object catch shadows only, set `is_shadow_catcher` on it in Cycles.
