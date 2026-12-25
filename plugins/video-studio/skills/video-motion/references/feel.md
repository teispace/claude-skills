# Making movement feel right

All frame counts are for 60 fps. Halve them for 30.

## Contents

- [Why it looks stiff](#why-it-looks-stiff)
- [Anatomy of a good entry](#anatomy-of-a-good-entry)
- [Blur](#blur)
- [Turning one thing into another](#turning-one-thing-into-another)
- [Moving type](#moving-type)
- [Camera in 2D](#camera-in-2d)
- [Texture and light](#texture-and-light)
- [Safety and comfort](#safety-and-comfort)

## Why it looks stiff

| You see | Cause | Cure |
| --- | --- | --- |
| Robotic | Straight-line speed | A curve with a long soft end |
| Floaty | Same slow curve for everything | Faster start; shorter for small things |
| Cheap bounce | Several bounces, all alike | One overshoot of 3 to 8 percent, then rest |
| Like a slideshow | All leaves, then all enters | Let one thing stay and become the next |
| Nervous | Everything moves all the time | Hold. Move one group at a time. |
| Pasted on | No shadow, blur or shared light | Contact shadow, same light direction, a little grain |
| Shaking text | Positions snap to pixels | Move with `transform`, not `left` or `top` |
| Late | Things land after the beat | End the move on the beat: start it `duration` earlier |

## Anatomy of a good entry

For a card arriving from below, landing on beat 4 (frame 120):

| Frame | What |
| --- | --- |
| 92 to 96 | What is already there dips by 1 percent, making room |
| 96 to 110 | The card travels nine tenths of the way, stretched 4 percent, blurred along its path |
| 111 to 120 | It passes the mark by 5 percent; its shadow closes; it squashes 2 percent |
| 120 | The sound |
| 121 to 144 | It settles; the text on it arrives in turn, 3 frames apart |
| 144 to 210 | Nothing moves |

Stretch and squash keep the area: when it gets taller it gets narrower. Rigid things (glass, metal, phones) do not squash; they tilt a little and settle.

Things in the world move along arcs. Give a slight curve to any path longer than a third of the frame.

## Blur

- **Cheap and good:** blur in one direction with an SVG filter, `stdDeviation="0 12"`, sized from the speed: distance in one frame times 0.4.
- **True:** draw the frame at 8 to 16 moments across half a frame's time and average them. Slow, for hero shots.
- In Blender, turn on motion blur. Do not add a second one afterwards.
- None on text while it is being read.

Use `speed = position(t) - position(t - 1 / fps)`, so blur comes and goes by itself.

## Turning one thing into another

1. Match first: same place, size, turn and colour at the changing frame.
2. For outlines, interpolate SVG paths with the same number of points, or use a morphing library.
3. For unlike things, hide the change: at the fastest frame, behind a passing object, or at a full-frame colour.
4. Keep one thing constant all the way through, so the eye has a hold.
5. Look at the middle frame alone. It should be a picture.

## Moving type

- Words enter in reading order, 2 to 4 frames apart. Letters only for one or two short words.
- Reveal from behind an edge (a mask) more often than fading from nothing.
- Emphasis: weight, size or colour. One, not three.
- With a voice, a word appears 2 to 4 frames before it is heard, never after.
- With variable fonts, weight can move. Keep the line's width fixed, or the neighbours shake.
- Out: all together, quickly. Or let the next scene cover it.

## Camera in 2D

Put everything in one wrapper and move that. Give at least three layers different amounts: background 0.3, subject 1, foreground 1.6. A push of 3 to 5 percent over a scene keeps a still picture alive. Two pushes in a row in the same direction read as one; use that to join scenes.

## Texture and light

Flat colour bands and looks synthetic. Add a very soft gradient from the light's side, contact shadows (a tight dark one and a wide faint one), and fine grain (`studio render --grain 6`). Paper has fibre, screens have a reflection, prints are not quite even. One such detail a scene is enough.

## Safety and comfort

- No more than three flashes a second, above all large, bright or red ones. They can cause seizures. ffmpeg has a `photosensitivity` filter that helps to find them.
- Large fast zooms and spins make some people sick. Keep something still in the frame.
- Contrast of at least 4.5 to 1 for text, over the brightest and the darkest frame behind it.
- Meaning never by colour alone.
