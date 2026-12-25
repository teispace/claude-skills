---
name: video-study
description: Studies sample or reference videos closely - cuts, tempo, transitions, how things land, type, colour, camera, sound - and turns them into rules for a new film without copying it. Use when someone shares a video, link or competitor's ad and says they want something like it, asks how an effect was done, or asks for a frame-by-frame breakdown.
license: MIT
compatibility: Needs Python 3.9+, ffmpeg, and the video-studio skill beside this one.
---

# Studying a sample

Most people watch a sample and remember its mood. This is about finding what makes the mood: which frame, how many of them, what moves and what waits.

Learn the grammar, not the sentences. Timing, rhythm and structure can be learned from anyone. Pictures, words, characters, music and a brand's own design belong to someone. A result that people would mistake for the sample is a failure.

`studio` stands for `python3 "${CLAUDE_SKILL_DIR}/../video-studio/scripts/studio.py"`.

## 1. Get the file

- A file: put it in `samples/`.
- A link: ask for the file, or save it only if the person may (see `video-footage`). Watching in a browser and taking stills is often enough.
- A long film: study the part they mean, with `--start` and `--seconds`.

Ask what they like about it, unless they said. "Make it like this" can mean the speed, the colours, the humour or the budget.

## 2. Measure

```bash
studio study samples/ad.mp4
```

It writes `study.md` and `study.json` with each shot's length, movement, light and colours, the tempo, the share of cuts on the beat, and the loudness. It also makes pictures: an overview, a strip of twelve frames at each of the first cuts, and one at each fast move that stops.

It counts hard cuts only. A long shot with high movement usually hides dissolves or things that turn into the next. Look there with your own strips.

## 3. Look, in three passes

**Pass one, the whole.** Open every overview page. Write one line on the story, and where the energy rises, rests and ends.

**Pass two, the joins.** Open each `cut-` strip. For every join write what carries the eye across: a shape, a colour, a movement, a sound, or nothing.

**Pass three, the details.** Open each `landing-` strip and make more where something catches the eye:

```bash
studio strip samples/ad.mp4 --at 4.2 --count 18 -o samples/studies/ad/logo-in.jpg
studio sheet samples/ad.mp4 --start 4 --end 6 --every 0.1 -o samples/studies/ad/turn.jpg
```

Count frames. "It pops in" is not a finding. "Arrives in 7 frames with vertical blur, passes the mark by about 6 percent, back in 9 frames, shadow one frame later" can be built. What to look for in movement, type, colour, camera and light: [references/reading.md](references/reading.md).

## 4. Fill in the table

Complete "What the pictures show" in `study.md`. Rules:

- Every claim has a time. Someone else must be able to check it.
- Keep "I saw", "I measured" and "I think" apart.
- You cannot hear it. Say what the numbers show, and ask the person what the sound does at three named moments.
- Count what is not there: scenes without words, moments of stillness, silence. Restraint is easy to miss.

## 5. Turn it into rules

End with a short page the storyboard can use:

| Learned | Rule for our film | Changed so it is ours |
| --- | --- | --- |
| Cuts fall on every second beat, then stop for two bars before the name | Rest for four beats before the name | Our rest is a hand closing a box, not a black screen |

Give three to seven rules. Then name what will **not** be taken: the look, the phrases, the characters, the signature move. With several samples, find what they share (that is the genre) and where they differ (that is the choice).

## 6. Trends

When someone asks what is current, search now and write the date and source of each claim. Most "trends of the year" lists are written by companies selling something, so treat them as opinion and look at real recent films. Use a trend only if it serves the idea. A film that chases one looks old in a year.

## Done when

- Every picture was opened, not only made
- Each finding has a time or a number
- There are three to seven rules and a list of what stays theirs
- The person has agreed that these are the things they liked

Next: `video-story`.
