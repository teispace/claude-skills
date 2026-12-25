# Remotion, HyperFrames, Manim and others

Read on 2026-12-25. These tools were studied through their documents and code. **Remotion, HyperFrames and Manim were not run while writing this page**, so check commands against their current documentation.

## Contents

- [How any engine joins the film](#how-any-engine-joins-the-film)
- [Remotion](#remotion)
- [HyperFrames](#hyperframes)
- [Manim](#manim)
- [Skia and other drawing libraries](#skia-and-other-drawing-libraries)

## How any engine joins the film

Two ways:

1. **As a clip.** Render to a high-quality file, put it in `work/`, and use a `footage` scene. Simple and works for all.
2. **As frames.** A `command` scene runs the program and expects `f00000.png` onwards:

```json
{"name": "proof", "in": 0, "out": 240, "engine": "command",
 "command": ["node", "draw.mjs", "--out", "{out}", "--size", "{width}x{height}", "--fps", "{fps}", "--count", "{count}"]}
```

Read times from `beats.json` in both cases, so a change of beat reaches every engine.

## Remotion

React components that draw a frame from `useCurrentFrame()`.

**Licence first.** Free for individuals, for non-profits, for companies of up to three people, and for evaluation. Larger companies need a paid licence, also when only rendering. Ask how many people the company has before choosing it. Terms: remotion.dev/docs/license/pricing.

**Use it when** the team writes React, when hundreds of versions come from data, when non-coders need a form to change inputs, or when renders run in the cloud.

- Start: `npx create-video@latest`. Preview: `npx remotion studio`. Render: `npx remotion render COMPOSITION out.mp4`.
- All movement from the frame number. CSS animation and `Math.random` break it; it has `random(seed)`.
- Import `beats.json` directly and place each scene with `<Sequence from={scene.in} durationInFrames={scene.out - scene.in}>`.
- For numbered frames, render an image sequence.
- Remotion publishes its own skills. Install them from its documentation for deeper help.

## HyperFrames

HTML compositions with timing in `data-` attributes and a paused GSAP timeline, from HeyGen, Apache-2.0. It has a large catalogue of blocks, a linter, a visual check and a studio.

**Use it when** the person already works with it or wants its blocks.

- `npx hyperframes init`, `add`, `preview`, `lint`, `check`, `snapshot`, `render`.
- It sends usage data in many regions unless told not to. Tell the person, and set `DO_NOT_TRACK=1` or run `npx hyperframes telemetry disable` if they prefer.
- It downloads its own browser and parts on first use. Ask first on a slow connection or a full disk.
- Its compositions have a GSAP timeline registered on the page. The same timeline works in our renderer with a three-line `seek`.
- Its own skills explain its rules. Follow them for its projects.

## Manim

Python scenes for mathematics; the Community edition is the maintained one. Formulas need LaTeX.

- `manim -qh scene.py SceneName` for high quality, `-ql` for a quick look, `-t` for a transparent background.
- Set the background and font to the film's. The default look is known to everyone.
- One idea a scene. `self.wait()` for as long as the voice explains.

## Skia and other drawing libraries

`skia-python` or CanvasKit draw tens of thousands of shapes quickly with good text. p5.js and PixiJS run inside an HTML scene: turn their own loop off (`noLoop()`, or stop the ticker) and draw from `seek`. Motion Canvas has its own editor and exports image sequences.
