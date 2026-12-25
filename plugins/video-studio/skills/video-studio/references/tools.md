# Choosing tools

Facts were read on 2026-12-25 from each project's own page. Versions, prices and licences move: check again before a purchase or a public claim.

## Contents

- [Making pictures](#making-pictures)
- [Cutting and converting](#cutting-and-converting)
- [Speech, voice and sound](#speech-voice-and-sound)
- [Getting and cleaning material](#getting-and-cleaning-material)
- [Paid generation](#paid-generation)
- [When a tool is missing](#when-a-tool-is-missing)
- [Installing](#installing)

## Making pictures

| Tool | Best at | Not for | Licence and cost |
| --- | --- | --- | --- |
| **Built-in HTML renderer** (`studio render`) | Type, layout, SVG, canvas, CSS and Web Animations, WebGL; exact frames; carries on after a stop | `<video>` tags inside a page (use a footage scene); long live simulations | MIT. Uses the browser you have. |
| **GSAP** 3.15 | Timelines, staggering, morphing, text splitting, inside an HTML scene | Simple fades, where `stage.js` or CSS will do | Free, also for commercial films. Its licence forbids building a no-code animation builder that competes with Webflow. |
| **Lottie** (lottie-web 5.13) | Playing a designer's After Effects export | Designing from nothing | MIT. Each animation file has its own licence. |
| **Remotion** 4.0 | React teams, many versions from data, rendering in the cloud | Anyone who does not want React, or whose company does not fit the free licence | Free for individuals, non-profits, companies of up to 3 people, and for trying it out. Others need a company licence: from $25 a seat a month for creators; for automated rendering $0.01 a render with a $100 monthly minimum. See remotion.dev/docs/license/pricing. |
| **HyperFrames** 0.10 | HTML films with a large catalogue of ready blocks, checks and a studio view | Offline work; people who do not want usage data sent (it can be turned off) | Apache-2.0. Hosted parts need an account. |
| **Motion Canvas** 3.17 | Diagrams written as TypeScript generators | Photos and footage | MIT |
| **Manim** Community 0.22 | Maths, graphs, geometry that builds up | Brand work, UI | MIT. Formulas need LaTeX. |
| **CanvasKit / skia-python** | Thousands of shapes, exact text and paths without a page | Layout | BSD-3 |
| **Blender** 5 | Real light, materials, cloth, physics, product shots | Flat type and UI | GPL. What you render is yours. |
| **three.js** 0.188 | Light 3D, particles, shaders, and 3D mixed with HTML | Soft shadows and glass at film quality | MIT |
| **p5.js**, **PixiJS** | Generative art; many sprites | Precise typography | LGPL-2.1; MIT |

Rule of thumb: start with the built-in renderer. Move to another when a scene needs something it does better, not because it is there.

## Cutting and converting

| Tool | Best at | Not for | Licence |
| --- | --- | --- | --- |
| **FFmpeg** | Everything mechanical: cut, join, scale, filter, encode, measure | Judging a take | LGPL or GPL, depending on the build |
| `studio assemble` | Cutting from a readable list, with only changed clips made again | Many layers | MIT |
| **auto-editor** 31 | Removing silence or stillness fast; exports timelines for Premiere, Resolve and Final Cut | Deciding which pauses matter | Unlicense |
| **PySceneDetect** 0.7 | Finding shots in long films, fades included | | BSD-3 |
| **A person's editor** (Resolve, Premiere, Final Cut) | Last trims by feel | Being driven by a script | Own terms. Hand over a folder of clips and the cut list. |

## Speech, voice and sound

| Tool | Best at | Watch for | Licence and cost |
| --- | --- | --- | --- |
| **mlx-whisper** | Transcripts on Apple chips | | MIT |
| **faster-whisper** | Transcripts on NVIDIA cards, or on the processor with int8 | No command of its own; a few lines of Python | MIT |
| **whisper.cpp** | One small program, every system | Models are downloaded separately | MIT |
| **openai-whisper** | The reference version | Slow without a graphics card | MIT |
| **WhisperX** | Tighter word times, who speaks when | Heavy to install; speaker models need an account and accepted terms | BSD-2 |
| **ElevenLabs** | Natural voices in many languages, effects, music, transcripts | Terms differ by plan and by product; see `video-sound` | Paid by credit. The free plan is not for commercial use. |
| **Kokoro** 0.9 | A free local voice in English, Spanish, French, Hindi, Italian, Japanese, Portuguese and Chinese | Python 3.10 to 3.12 | Apache-2.0 |
| **Chatterbox** | Free local voice and cloning | Clone only with consent | MIT |
| **Piper** | Very light local voices | The maintained version is GPL-3.0; each voice has its own licence | GPL-3.0 |
| **Demucs** 4 | Splitting a song into voice, drums, bass and rest | Splitting does not give you rights to the song | MIT |
| `studio fx` | Clicks, whooshes, thuds, risers, bells, a rhythm to time against | Rich sound design | MIT, no rights to clear |

## Getting and cleaning material

| Tool | Best at | Watch for | Licence |
| --- | --- | --- | --- |
| **yt-dlp** | Saving a video you own or may use | A site's rules and copyright still hold. YouTube needs a JavaScript engine such as Deno. | Unlicense |
| **Playwright** 1.66 | Screenshots and recordings of a web page | Use test accounts and test data | Apache-2.0 |
| **rembg** 2 | Cutting people and things out of photos | Hair; each model has its own licence | MIT |
| **Real-ESRGAN** | Enlarging pictures | Invents detail; not for evidence or faces of real people | BSD-3 |

## Paid generation

Clip, picture, voice and music services change models, prices and terms every few weeks. Do not name a price from memory. Open the provider's own model and price pages, note the date, work out the cost of the shots in the storyboard with a third extra for retries, and ask. Method: `video-footage` and `video-sound`.

## When a tool is missing

| Missing | Do this |
| --- | --- |
| Node 22 or a Chromium browser | Install one, or make scenes with Blender, Manim or footage |
| Subtitle filter in ffmpeg | Nothing: `studio captions burn` draws in the browser |
| `vidstab` in ffmpeg | `deshake`, or stabilise in an editor |
| Blender | Fake depth in HTML with layers, or use three.js |
| A graphics card | EEVEE or three.js in place of Cycles, smaller size, fewer samples, or a rented machine |
| Speech tools | Ask for a transcript, or for permission to install one in a virtual environment |
| A voice | `studio voice` with the computer's voice for timing; record a person for the film |
| Any paid service | The storyboard should not depend on it. Say what the free version would look like. |

## Installing

Ask first when it is large, global or paid. Python tools go into an environment that can be deleted:

```bash
python3 -m venv work/venv
work/venv/bin/pip install faster-whisper
```

On Windows the folder is `work\venv\Scripts`. Speech models take from about 0.1 to 3 GB; say so before downloading. When the job is done, offer to remove them.
