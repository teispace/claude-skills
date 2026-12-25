---
name: video-motion
description: Builds motion graphics as code - moving type, animated logos, charts and infographics, product and app screens, 2D scenes, lower thirds, overlays, loops - with HTML, GSAP, SVG, canvas, Lottie, Manim, Remotion or HyperFrames, rendered frame by frame. Use when a video needs designed or animated graphics, or when existing animation feels stiff, cheap or template-like.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg, Node 22+, Chrome, Edge or Chromium, and the video-studio skill beside this one.
---

# Motion graphics

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

Work from an approved storyboard for anything longer than a single card (`video-story`). For one title or a short loop, start at step 1 and keep it small.

## 1. Settle the look before the first scene

Write it in `storyboard.md` under "Look", and use the same values in every scene:

| Decide | Example |
| --- | --- |
| Colours | One ground, one ink, one accent, from `brand/`. The accent marks one thing a scene. |
| Type | One family, two weights, two or three sizes. Real font files in `assets/fonts/`. |
| Material | Paper, glass, screen, chalk, metal. What is it made of, and where is the light? |
| **One family of movement** | "Things slide in from their own side, pass the mark a little, settle in half a second; leaving is twice as fast." |
| Camera | Still, or one slow drift |

A film looks designed when everything moves as if it had the same weight. It looks like a template when each element has a different trick.

## 2. Make a scene

```bash
studio beats scene price --beats 8
```

This writes `scenes/price/index.html`, which works at once. The page draws the picture for any moment it is asked for, and never runs on its own clock:

```html
<script type="module">
  import { stage, split, ease } from '../_lib/stage.js';
  const words = split(document.querySelector('h1'));
  stage(({ t, beats, ramp, spring, data }) => {
    words.forEach((w, i) => {
      const start = beats(1) + i * 0.05;
      w.style.opacity = ramp(start, start + 0.1);
      w.style.transform = `translateY(${(1 - spring(start)) * 0.5}em)`;
    });
  });
</script>
```

- `beats(n)` gives the time of beat n, so moves land with the music. Never type seconds that the grid already knows.
- Words come from `data.words`, which is `beats.json` cut to this scene.
- Use `random(seed)` from `stage.js`, never `Math.random` or `Date`.
- Open the page in a browser to see it play. Space stops it and the arrow keys step.
- Size with `vmin`, `cqw` or percent, so the same scene can be composed for tall and wide.

GSAP, Lottie, canvas, WebGL, plain CSS, fonts and transparent layers: [references/html-scenes.md](references/html-scenes.md).

## 3. Make it feel right

The numbers that matter most, at 60 fps:

| Move | Frames | Curve |
| --- | --- | --- |
| Small things in | 14 to 24 | Fast start, long soft end |
| Large things in | 30 to 48 | The same, with one small overshoot |
| Going out | 8 to 14 | Slow start, fast end |
| Between items in a row | 2 to 4 | |
| Camera | 120 and more | Soft at both ends |
| Something becomes something else | 24 to 45 | Steady middle, so the eye can follow |

1. **Nothing starts or stops at once.** Big parts first, details 2 to 6 frames later.
2. **Weight.** Heavy things start slowly and do not bounce. Light things do.
3. **Contact.** When something lands, the thing it lands on answers: a dip, a shadow that closes, a sound.
4. **Blur along the path** when something crosses more than about 5 percent of the frame in one frame.
5. **Then hold.** Movement means something only next to stillness.
6. **Arrive with meaning.** A price is counted out, a map is drawn, a message is typed. A fade says nothing.

Causes and cures for stiff animation, anticipation, squash, arcs, morphing, type and texture: [references/feel.md](references/feel.md).

## 4. Charts, screens and logos

- **Charts:** one message, true axis, value shown in words at the end. The eye follows one change at a time.
- **App and web screens:** real screenshots or the real interface with test data, never a redrawn guess. Move the camera to where the finger goes. Show the pointer or a touch.
- **Logos:** from the brand's own vector file. Never change its shape, colour or spacing. Animate how it arrives, and let it rest at least two seconds.

Recipes: [references/charts-screens-logos.md](references/charts-screens-logos.md).

## 5. Look, then render

```bash
studio render --still 40 130 220 --size 1280x720
studio render --scene price --size 1280x720 --workers 3
studio render --size 1280x720
studio strip review/launch-1280x720.mp4 --at 4.0 --count 18 -o review/price-in.jpg
```

Open the stills and the strip. Ask of each frame:

- Where does the eye go first? Is that the right place?
- Is any text cut, touching an edge, on two lines when it should be on one, or in a fallback font?
- Is anything there that says nothing? Remove it.
- In the strip: does the largest step have blur, does it settle, do parts arrive in turn?
- Do the last frame of this scene and the first of the next belong together?

Then render the final size. Frames that are done stay done.

## Other engines

Use **Remotion** for a React codebase or many versions from data, **HyperFrames** for its ready blocks, **Manim** for maths. All can hand over numbered frames through a `command` scene. How, with licences and limits: [references/other-engines.md](references/other-engines.md).

## Done when

- Stills from start, middle and end of each scene were opened and are right, in every shape
- The fastest move of each scene was seen in a strip
- All scenes share one family of movement, one type system and one accent
- `studio beats check` finds nothing wrong

Next: `video-sound`, then `video-deliver`.
