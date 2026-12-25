// A small timeline for scenes drawn frame by frame. No packages, no clock of its own:
// the same moment always gives the same picture, in any order.
//
//   import { stage, ease, ramp, spring, random } from '../_lib/stage.js';
//   stage(({ t, frame, beat, ramp }) => { box.style.opacity = ramp(0, 0.4); });
//
// Opened in a browser, the page plays in a loop. Space stops it, the arrow keys step one frame,
// and ?t=1.5 opens it still at that moment.

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

export const ease = {
  linear: (x) => x,
  in: (x) => x ** 3,
  out: (x) => 1 - (1 - x) ** 3,
  inOut: (x) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2),
  outExpo: (x) => (x >= 1 ? 1 : 1 - 2 ** (-10 * x)),
  outBack: (x, s = 1.4) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2,
};

/** Goes from `from` to `to` between two moments, and stays put outside them. */
export function ramp(t, start, end, { from = 0, to = 1, ease: curve = ease.out } = {}) {
  const x = end > start ? clamp((t - start) / (end - start)) : Number(t >= start);
  return from + (to - from) * curve(x);
}

/** 0 to 1 like a weight on a spring let go at `start`. Damping under 1 overshoots; 0.5 is lively, 0.8 is calm. */
export function spring(t, start = 0, { speed = 14, damping = 0.6 } = {}) {
  const s = t - start;
  if (s <= 0) return 0;
  const d = Math.min(damping, 0.999);
  const w = speed * Math.sqrt(1 - d * d);
  return 1 - Math.exp(-d * speed * s) * (Math.cos(w * s) + (d * speed / w) * Math.sin(w * s));
}

/** Numbers that look random and are the same every time. Use in place of Math.random. */
export function random(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}

/** Wraps each word, or each letter as a reader sees it, in a span and returns the spans. */
export function split(element, by = 'word', language) {
  const text = element.textContent;
  const parts = [...new Intl.Segmenter(language, { granularity: by === 'word' ? 'word' : 'grapheme' }).segment(text)].map((s) => s.segment);
  element.setAttribute('aria-label', text);
  element.textContent = '';
  const spans = [];
  for (const part of parts) {
    // Punctuation stays with the word before it, so a line never starts with a full stop.
    if (by === 'word' && spans.length && /^[^\p{L}\p{N}\s]+$/u.test(part)) { spans.at(-1).textContent += part; continue; }
    if (/^\s+$/.test(part)) { element.append(part); continue; }
    const span = document.createElement('span');
    span.style.display = 'inline-block';
    span.textContent = part;
    element.append(span);
    spans.push(span);
  }
  return spans;
}

/** Calls draw({ t, frame, beat, beats, data, ramp, spring }) for every frame. `beat` counts from the start of the scene. */
export function stage(draw, { seconds = 4 } = {}) {
  const data = window.studio ?? {};
  const fps = data.fps ?? 60;
  const beatFrames = data.beat_frames ?? fps / 2;
  const length = data.frames ? data.frames / fps : seconds;
  const at = (t, frame) => draw({
    t, frame, data, beat: frame / beatFrames, beats: (n) => (n * beatFrames) / fps, length,
    ramp: (a, b, o) => ramp(t, a, b, o), spring: (a, o) => spring(t, a, o),
  });
  window.seek = (t, frame = Math.round(t * fps)) => at(t, frame);
  if (data.rendering) return;

  const asked = new URLSearchParams(location.search).get('t');
  let frame = asked === null ? 0 : Math.round(Number(asked) * fps);
  let playing = asked === null;
  let last = performance.now();
  let spare = 0;
  addEventListener('keydown', (e) => {
    if (e.key === ' ') playing = !playing;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { playing = false; frame = Math.max(0, frame + (e.key === 'ArrowRight' ? 1 : -1)); }
  });
  const loop = (now) => {
    if (playing) {
      spare += ((now - last) / 1000) * fps;
      frame = (frame + Math.floor(spare)) % Math.max(1, Math.round(length * fps));
      spare %= 1;
    }
    last = now;
    at(frame / fps, frame);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
