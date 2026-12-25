---
name: video-edit
description: Edits real footage - trims, removes pauses and bad takes, cuts talking heads, interviews and podcasts, pulls shorts and reels out of long videos, builds event films and montages, reframes, stabilises, speeds up and colour-corrects. Use when someone has recorded video and wants it cut, tightened, joined, cleaned up, turned into clips or colour matched, with ffmpeg or auto-editor.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg and the video-studio skill beside this one. A speech tool for edits by transcript.
---

# Editing footage

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

**Quick lane:** for one trim, join or change of speed, do it, look at the result and report. No project needed. Recipes: [references/recipes.md](references/recipes.md).

## 1. Know the footage

```bash
studio catalog raw
```

Read `catalog.md`, then open the contact sheets. Note problems: changing frame rate, HDR, wrong way up, no sound, copies. For speech, make a transcript with word times first (`video-captions`). An edit of someone talking is mostly an edit of text.

## 2. Decide the story before cutting

| Footage | Decide |
| --- | --- |
| One person talking | The best take of each sentence; what can go; where to cover a cut |
| Interview, podcast | The themes; which answers stand alone |
| Event, travel | Beginning, one high moment, end; whose day is it? |
| Screen lesson | The result; steps; what is waiting time |
| Shorts from a long video | Moments that are complete without the rest |

Write it as a list with times and one line of reason each, and show it before cutting in the standard and film lanes. Meaning must not change: do not join halves of two sentences into a third that was never said.

## 3. The cut list

A cut list is a small file that both of you can read and change:

```json
{"fps": 30, "width": 1080, "height": 1920, "clips": [
  {"file": "raw/talk.mp4", "in": 12.40, "out": 18.95, "x": 0.42, "note": "take 3, the clear one"},
  {"file": "broll/shot/hands.mp4", "in": 3.0, "out": 5.0, "mute": true, "note": "covers the cut"}
]}
```

```bash
studio pauses raw/talk.mp4 -o work/cut.json
studio assemble work/cut.json -o review/edit-v1.mp4
```

`pauses` proposes a list without the gaps. It listens for level only, so read its result against the transcript. `assemble` makes each clip once and keeps it: changing a line remakes only that clip. Sound and picture stay in step to the sample, and each join gets a few milliseconds of fade against clicks.

A clip can have `speed`, `gain`, `mute`, `fit` (fill, pad or blur), `x` and `y` for the crop, `filter` for colour, and `note`.

## 4. Where to cut

- **On a thought.** Start just before the first word, and end after the last sound and a breath.
- **Leave air.** Cut pauses to 0.15 to 0.35 s, not to nothing. Keep the pause before something important.
- **Not every "um".** Take out those that disturb. Someone who never breathes is not believed.
- **On movement.** A cut in the middle of a gesture is invisible; one between two still poses jumps.
- **Change enough.** Between two shots of one person, change the size by at least a fifth, or put something else between them.
- **Sound first.** Let the next sound begin 3 to 8 frames before its picture. It joins scenes better than any effect.
- **Transitions:** none, nearly always.

Pauses, best takes, two cameras, podcasts with several speakers, shorts and reels, events and lessons: [references/kinds.md](references/kinds.md).

## 5. Look at every join

```bash
studio sheet review/edit-v1.mp4 --at 6.4 6.6 14.1 14.3 -o review/joins.jpg
studio check review/edit-v1.mp4
```

Two pictures for each join, just before and after. Look for jumps, blinks, half-open mouths, changed light, objects that move by themselves. Then ask the person to listen to the joins: a cut breath cannot be seen.

## 6. Colour and repair

After the cut, never before. In this order: exposure, white, contrast, match shots to one reference, then a look. Compare on a sheet. Keep skin believable, and check it on every skin tone in the film. Stabilising, noise, flicker, HDR phone footage, wind and hum: [references/recipes.md](references/recipes.md).

## 7. Hand over to an editor

Some people want to finish in Resolve, Premiere or Final Cut. `auto-editor talk.mp4 --export premiere` (or `resolve`, `final-cut-pro`) gives a timeline without silences. Otherwise give them the clips folder, the cut list and the transcript.

## Done when

- Every join was seen on a sheet
- A person has listened from start to end
- `studio check` finds nothing wrong
- The people filmed would agree that they meant what the edit says

Next: `video-captions`, `video-sound`, `video-deliver`.
