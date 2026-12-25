---
name: video-3d
description: Makes 3D scenes and product shots for video with Blender (scripted or through MCP) and three.js - modelling, materials, lighting, camera moves, physics, particles, 3D text, turntables - rendered to exact frames. Use when a video needs real objects, depth, glass, metal, cloth or a flying camera, or when a Blender or three.js scene looks fake, flat or renders too slowly.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one. Blender 4.2+ for Blender scenes; Node 22+ and a Chromium browser for three.js.
---

# 3D for film

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. Does it need 3D?

3D is worth its cost when light, material or a moving camera tells the story. For flat type, a card that tilts or an icon, CSS transforms in `video-motion` are quicker and sharper.

| Need | Use |
| --- | --- |
| Product shots, glass, metal, cloth, soft light, physics | Blender with Cycles |
| The same in a hurry, or on a small computer | Blender with EEVEE |
| Particles, shaders, thousands of copies, 3D mixed with HTML text | three.js |
| Finding a shot together with the person | Blender through MCP, then written as a script |

## 2. Plan the shot

Before any code write: what is it, where do we look, where is the light, what moves, on which beat does it stop, and what will it turn into? Collect three photographs of the real thing. Measure it. Real sizes give real light, real depth of field and real falls.

## 3. Build in five looks

Each step ends with a picture you open. Do not go on from a bad one.

```bash
studio beats scene jar --beats 8 --engine blender
studio render --still 60 --size 960x540
```

1. **Grey.** Shapes, camera and lens only. Is the outline readable? Is there one subject?
2. **Light.** Still grey. One main light from the side or behind, one weak fill, one edge. If grey clay looks good, the shot will too.
3. **Material.** Roughness matters more than colour. Nothing is perfectly smooth, clean or sharp-edged.
4. **Movement.** Draw at 480x270 and look at a strip. Starts and stops soft, lands on the beat.
5. **Finish.** Depth of field, motion blur, grain. A little less than you think.

`scenes/jar/scene.py` starts as a working scene that shows the pattern. It reads its size, frames and beat from `studio.job()`, so tall and wide come from one file.

## 4. Rules for a scene that renders again

- Everything is in the script or in files beside it. No unsaved clicks.
- Start with `studio.empty()`, never from someone's default file.
- Positions follow from the frame number, or from keyframes. Fix every seed.
- Physics: bake it first and keep the bake in the scene folder; frames are not always drawn in order.
- Models and textures have a row in `licences.csv`.
- Check names against the installed version. Blender's Python changes between releases, and code from memory is often for an older one.

Code for materials, light, camera, text, cloth, copies, compositing and speed: [references/blender.md](references/blender.md). For three.js: [references/threejs.md](references/threejs.md).

## 5. Why does it look fake?

| You see | Cure |
| --- | --- |
| Plastic everywhere | Vary roughness with a texture; tint the shadows |
| Floating | Contact shadow, a real floor, weight in the landing |
| Flat | Light from the side or behind, not from the camera. Darken what does not matter. |
| Toy-sized, or giant | True sizes; longer lens; less blur for large things |
| Edges cut like paper | Bevel every edge by a small amount |
| Empty reflections | Give shiny things something to reflect: large white cards, a window, a light map |
| Burned or grey | Exposure and view transform: AgX or Filmic for photographs, Standard for exact brand colours |
| Noise that crawls | More samples, a denoiser, or less glass |
| Camera like a drone in a game | Slower, one axis, soft ends, longer lens |

## 6. Time and render

Time two frames at final size on the heaviest moment, multiply, and tell the person before starting (`video-studio`, machine reference). `studio render` starts Blender afresh every 60 frames to keep memory level, and carries on where it stopped.

If it is too slow: smaller size and enlarge, fewer samples with denoising, EEVEE, fewer bounces, 30 fps for this scene, a still with a moving 2D camera, or a rented machine. In that order.

## Working through MCP

See the MCP reference in `video-studio`. Save first. Small steps with a picture after each. At the end write the scene as `scene.py` and render it once without the server, to prove that it stands alone.

## Done when

- Each of the five looks was opened and judged
- A strip shows the start, the fastest part and the stop of every move
- The scene renders from its script on its own, in every shape
- Brand colours were compared with the real values

Next: `video-motion` for words over it, `video-sound` for what it sounds like when it lands.
