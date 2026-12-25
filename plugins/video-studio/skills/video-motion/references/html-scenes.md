# HTML scenes

## Contents

- [What the renderer promises](#what-the-renderer-promises)
- [stage.js](#stagejs)
- [GSAP](#gsap)
- [CSS and Web Animations](#css-and-web-animations)
- [Lottie](#lottie)
- [Canvas and WebGL](#canvas-and-webgl)
- [Fonts](#fonts)
- [Pictures and footage](#pictures-and-footage)
- [Layers](#layers)
- [Wide and tall from one scene](#wide-and-tall-from-one-scene)
- [Libraries offline](#libraries-offline)
- [Speed](#speed)

## What the renderer promises

For each frame it calls `window.seek(seconds, frame)`, waits for the promise if there is one, and takes a picture at exact size in sRGB. Several pages work at once, so **frames are asked for in any order**. A scene that adds to a value each time it is called will be wrong. Everything must follow from the time.

It waits for `window.ready` (a promise you may set), for fonts and for images. It stops with a message when a file is missing or a script fails.

## stage.js

| Call | Gives |
| --- | --- |
| `ramp(a, b, {from, to, ease})` | A value between two moments, still outside them |
| `spring(a, {speed, damping})` | 0 to 1 with overshoot. Damping 0.5 lively, 0.6 normal, 0.8 calm |
| `beats(n)` | Seconds of beat n in this scene |
| `ease.in, out, inOut, outExpo, outBack, linear` | Curves |
| `split(element, 'word' or 'letter')` | Spans, whole letters in every script |
| `random(seed)` | A function giving the same numbers each time |
| `data` | fps, beat_frames, frames, width, height, words, draft |

`data.draft` is true for `--draft`: use it to leave out blur and heavy effects.

For joined scripts such as Arabic, and for Devanagari and others with conjuncts, move whole words. Splitting into letters breaks the shapes.

## GSAP

Make the timeline paused, and let the renderer set its time:

```html
<script src="../../../../assets/lib/gsap.min.js"></script>
<script>
  const beat = studio.beat_frames / studio.fps;
  const tl = gsap.timeline({ paused: true });
  tl.from('.card', { yPercent: 40, opacity: 0, duration: 0.5, ease: 'power3.out', stagger: 0.05 }, beat * 2);
  window.seek = (t) => { tl.seek(t, false); };
</script>
```

- One timeline holds everything. `gsap.to` outside it runs on the real clock and will be missed.
- No `repeat: -1`. Work out the number of repeats.
- Use `immediateRender` with care: two `from` tweens on one property fight.
- Prefer transforms and opacity. Moving `top`, `left` or `width` shakes, because text snaps to whole pixels.
- To play it in a browser, add `if (!window.studio) tl.play();` and give `studio` a stand-in.

## CSS and Web Animations

With no `seek`, the renderer pauses every running animation and sets it to the moment. Keyframes with `animation-delay` and `animation-fill-mode: both` just work. Transitions do not, because nothing triggers them.

## Lottie

```js
const anim = lottie.loadAnimation({ container, renderer: 'svg', loop: false, autoplay: false, path: 'logo.json' });
window.ready = new Promise((done) => anim.addEventListener('DOMLoaded', done));
window.seek = (t) => anim.goToAndStop(Math.min(t * anim.frameRate, anim.totalFrames - 1), true);
```

Files from sharing sites have licences of their own. Write a row in `licences.csv`.

## Canvas and WebGL

Clear and draw the whole picture for each time. Create WebGL contexts with `preserveDrawingBuffer: true`. For particles, work out each position from its seed and the time instead of stepping. When something must be simulated, run it once from the start in `window.ready` and keep every frame's positions. three.js: see `video-3d`.

## Fonts

```css
@font-face { font-family: Film; src: url(../../../../assets/fonts/film.woff2); font-weight: 100 900; }
```

System fonts differ between computers. A film that will be rendered again needs the font file. For more than one script, name a font for each and test a real sentence, not single letters. Turn on `font-variant-numeric: tabular-nums` for counting numbers, or they shake.

## Pictures and footage

Paths are relative to the page, and the whole project folder is readable. Use pictures at least as large as they will appear, times the zoom.

`<video>` does not follow `seek` reliably. Use a `footage` scene below and an HTML `layer` above, or turn a short clip into pictures and choose the picture by frame number.

## Layers

`studio beats scene captions --beats 16 --start 0 --layer` gives a scene with a transparent background over the others. Good for titles, lower thirds, frames and grain that cross several scenes. Keep the page's background empty.

## Wide and tall from one scene

```css
.film { display: grid; grid-template-columns: 1fr 1fr; }
@media (max-aspect-ratio: 1/1) { .film { grid-template-columns: 1fr; grid-template-rows: 3fr 2fr; } }
```

Read `studio.width` and `studio.height` in scripts when positions are computed. Check each shape with its own stills. See `video-deliver` on composing for tall.

## Libraries offline

Keep libraries in the project, not on a delivery network: the film must render in a year, on a train. Download once into `assets/lib/`, note the version and licence in `licences.csv`.

```bash
mkdir -p work/get && cd work/get && npm pack gsap@3.15.1 && tar xzf gsap-*.tgz
```

## Speed

Large blurs, many shadows, `backdrop-filter` and huge SVG filters are slow. Draw a blurred picture once and move it. Four pages at once are seldom twice as fast as two.
