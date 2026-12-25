# Charts, screens and logos

## Contents

- [Charts](#charts)
- [App and web screens](#app-and-web-screens)
- [Logos](#logos)
- [Lower thirds and labels](#lower-thirds-and-labels)
- [Loops](#loops)

## Charts

1. Write the sentence the chart must prove. Remove what does not help it.
2. Keep the source, date and unit on screen, small.
3. Bars start at zero. Lines may not, but then mark it.
4. Order: axis, then data, then the highlight, then the number in words. About a beat each.
5. Colour: everything quiet, one series in the accent.
6. Draw lines from left to right at even speed, because time is even. Grow bars together, not one by one, unless the order is the story.
7. Count numbers with a curve that slows at the end, in tabular figures, and stop on the exact value. Test the last frame.
8. When one chart changes into another, keep each mark's identity: the same dot goes to its new place.

```js
const shown = Math.round(ramp(beats(2), beats(5), { to: 18420, ease: ease.outExpo }));
label.textContent = shown.toLocaleString('en');
```

## App and web screens

- Real interface, test account, invented but likely data. No real people's names, messages or numbers.
- Clean it: no notifications, full battery, tidy tabs, one language.
- Capture at two to three times the size it will appear (`video-footage`).
- **Rebuild only what moves.** Use the screenshot as the ground, and cut the button, card or message out as its own element.
- Follow the attention: wide to know where we are, move in before the tap, tap with a ring and a dip, move with the result.
- Speed up typing and waiting. Never hide a wait that customers will notice; that is a false claim.
- A device frame helps only when the device matters. Often the bare screen is larger and better. Check the maker's rules for using its device pictures.

Camera on a screen, with the target at `x`, `y` in shares of the picture:

```js
const zoom = ramp(beats(2), beats(3), { from: 1, to: 2.4, ease: ease.inOut });
screen.style.transformOrigin = '0 0';
screen.style.transform = `translate(${50 - x * 100 * zoom}%, ${50 - y * 100 * zoom}%) scale(${zoom})`;
```

Clamp the shift so that no edge of the screenshot shows.

## Logos

- Use the SVG in `brand/`. If there is only a small picture, ask for the vector.
- Read the brand guide on clear space, colours and what must never be done to it.
- Find the move in the logo's own shape: a leaf grows, a wave rolls, a square is built. If nothing suggests itself, a clean reveal is better than an effect.
- It ends exactly as the original. Compare the last frame with the file.
- Hold for two seconds or more. The sound may ring on.

## Lower thirds and labels

Name in the larger size, role in the smaller. In for 20 frames, hold for as long as it takes to read twice, out for 10. In the lower left, clear of captions. As a `layer`, so it can cross a cut. Check spelling with the person named.

## Loops

Everything repeats a whole number of times in the length: use `Math.sin(2 * Math.PI * k * t / length)` with whole `k`. For noise, walk in a circle through it. Compare the first frame with the one after the last, which is not drawn: they must be equal, and the last drawn frame must be one step before.
