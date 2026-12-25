# Composing for tall and square

A tall film is a different film with the same story. It is held in one hand, half an arm away, with buttons over it.

## Contents

- [What changes](#what-changes)
- [Zones](#zones)
- [From wide to tall, scene by scene](#from-wide-to-tall-scene-by-scene)
- [In code](#in-code)
- [Square and 4:5](#square-and-45)

## What changes

| Wide | Tall |
| --- | --- |
| Side by side | Above and below |
| Moves left and right | Moves up and down, or towards us |
| One line of text | Three short lines, larger |
| Subject at a third | Subject in the middle, a little high |
| Landscape | Detail, face, hand |
| Camera goes past | Camera goes in |

Type: at least 4 percent of the height for text to be read.

## Zones

From the top: about 13 percent under the app's bar; then the best place for a title; the middle for the subject; captions at 60 to 72 percent of the height; the lowest quarter to third under the description. The right edge is under buttons, about 13 to 16 percent. `studio safe` draws it. The sizes are estimates, except where the platform publishes them.

Background and movement fill the whole frame. Only what must be read or recognised stays inside.

## From wide to tall, scene by scene

1. What is the one thing in this scene? Make it fill two thirds of the width.
2. What else is needed? Stack it. Leave out the rest.
3. Does the "turns into" still work? A line that ran to the right may now fall.
4. Break the words again, by meaning.
5. Is it slower? Often a tall scene needs less time, since there is less to find.

Keep `beats.json` the same when you can, so that sound fits both. When not, copy the video and give it its own grid.

## In code

HTML: container units and `@media (max-aspect-ratio: 1/1)` for another arrangement. Blender: `job["height"] > job["width"]` chooses another camera and lens. Footage scenes: another `x`. Render both and put stills side by side:

```bash
studio render --shape 9:16 --still 60 200 340
```

## Square and 4:5

For feeds. Closer to tall than to wide: one subject, text above or below. 4:5 takes more of the screen than square. A wide film with a designed title area above it can work for talks.
