---
name: video-story
description: Turns a brief into an approved plan for a video - the one idea, script, storyboard with what each thing turns into, beat grid in frames, still pictures and a moving storyboard. Use when someone needs a video concept, script, hook, voiceover text, shot list, storyboard or animatic, or when a video feels like a slideshow and needs an idea.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg, and the video-studio skill beside this one.
---

# From a brief to a plan

A film is cheap to change while it is a table. This skill ends with a plan someone has said yes to, and a rough version that already has the right timing.

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. Find out before writing

Read the brief, the brand's own words and pages, and the studies in `samples/studies/`. Use or handle the product if you can. Look for:

- the detail nobody else could show: a place, a tool, a habit, a number
- the words customers use themselves
- what everyone in this field does, so it can be avoided
- facts to prove, each with a source in `research/`

Search when a fact may have changed. Note the date.

## 2. Say the idea in one sentence

Write: "We see ___, and it becomes ___, so the viewer feels or knows ___."

Test it. Could a competitor put their name on it? Then it is not the idea yet. Does it still work with the sound off? Can someone retell it after one viewing?

Bring two or three ideas that truly differ, with the first five seconds of each. Recommend one and say why. Ways to find them, and shapes for whole films: [references/structures.md](references/structures.md).

## 3. Write the words

Decide first who carries the meaning: a voice, words on screen, or the pictures. Never all three with the same sentence.

- About 2.2 to 2.6 spoken words a second in English. Thirty seconds is 65 to 75 words, and fewer is better.
- On screen, a line stays about 0.4 s plus a third of a second a word. `studio beats check` measures it.
- Write for the ear: short sentences, one thought each, names said the way people say them.
- Cut the first sentence and see whether anything is lost. Often nothing is.
- Every claim is true and can be shown.

More on hooks, voice scripts and endings: [references/writing.md](references/writing.md).

## 4. Draw the storyboard as a table

In `storyboard.md`, one row a scene:

| Beat | Scene | Picture | Turns into | Words on screen | Sound |
| --- | --- | --- | --- | --- | --- |
| 0 | kettle | Steam rises from a kettle, close | The steam bends into a line, the line is a road | | Hiss, then a low note |
| 8 | road | The road from above, one red van | The van stops; its roof is a button | Every morning, 5:40 | Tyres on gravel |

**The "turns into" column is the film.** Name the thing in the frame that becomes the next scene. If a cell says "fade" or "next slide", think again. A plain cut is fine when it is meant: on a word, a beat or a movement.

Then check the whole:

- **First two seconds.** Something is already happening. Frame 0 is also the thumbnail.
- **Change.** Close and wide, busy and calm, fast and slow. Three scenes alike in a row are one too many.
- **Rest.** Before the most important moment, everything holds still.
- **One new thing at a time.** When words arrive, the picture waits.
- **The end.** The last move finishes, then name or logo holds for at least 2 seconds without moving.
- **Can we make it?** Mark each scene with its tool and its risk. Replace the riskiest one now.

For a tall version, write how each scene is composed again. Cropping a wide picture loses its subject.

## 5. Lay the beat grid

```bash
studio add launch --fps 60 --bpm 120 --seconds 30 --also 9:16
cd videos/launch
studio beats scene kettle --beats 8
studio beats scene road --beats 8 --engine blender
studio beats words "Every morning, 5:40" --start 10 --beats 4
studio beats end
studio beats check
```

At 60 fps and 120 bpm a beat is 30 frames. Scenes last 2, 4, 8 or 16 beats; one that breaks the pattern gets noticed, so spend that on the right one. With a finished voice, let the sentences set the times and put scenes on the nearest beat. With chosen music, take the tempo from `studio study` or from its maker.

Now **gate 1**: show the sentence, the table and the total length. Wait for a yes.

## 6. Make still pictures

One frame for each scene, at its most telling moment, in final quality:

```bash
studio render --still 120 380 640
```

Compare them side by side. Do they belong to one film? Is there one clear place to look in each? Would you stop for it? Fix colour, type, light and composition here, because a still takes seconds and a scene takes an hour. **Gate 2**: show them.

## 7. Make it move, roughly

Grey boxes and simple moves are fine. Timing must be right.

```bash
studio fx rhythm --bpm 120 --seconds 30 -o ../../audio/music/rhythm.wav
studio render --draft
```

Put the rhythm under `music` in `beats.json`, and run `studio mix` first. Watch for scenes that end before they are understood, words that leave early, and joins that need explaining. Change times in `beats.json` only. **Gate 3**: show the moving storyboard and ask, "Where did you lose interest?"

## Done when

- The idea fits in one sentence and belongs to this brand
- Every row has a "turns into" and a sound
- `studio beats check` reports nothing wrong
- Stills and moving storyboard are ticked in `storyboard.md` with a name and date

Next: `video-motion`, `video-3d` or `video-edit` for the scenes, `video-sound` for the sound.
