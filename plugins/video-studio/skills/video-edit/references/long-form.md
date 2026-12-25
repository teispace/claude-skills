# Long films

An hour or five hours need the same craft as a minute, and much more order. The tools work in parts, so length costs time and disk, not memory.

## Contents

- [Before cutting](#before-cutting)
- [In what order](#in-what-order)
- [A full podcast episode](#a-full-podcast-episode)
- [A documentary](#a-documentary)
- [A lecture, webinar or course](#a-lecture-webinar-or-course)
- [A recorded stream or game](#a-recorded-stream-or-game)
- [Wedding, concert, conference](#wedding-concert-conference)
- [Cost](#cost)

## Before cutting

```bash
studio catalog raw
studio proxy raw -o work/proxies
studio sync raw/mic.wav raw/cam-a.mp4 raw/cam-b.mp4 -o work/cut.json
```

1. Two copies of the footage on two disks. Work on neither.
2. Transcript with word times and speakers for everything spoken (`video-captions`). For an hour, use the local tool overnight or a paid one after a yes.
3. One text file, `research/log.md`: time, who, what, how good. This is the map; do not read the whole transcript again and again.

## In what order

1. **Paper edit.** Choose lines from the transcript and put them in order, as text. The person reads it. Changing it costs minutes.
2. **Stringout.** All chosen parts, one after another, rough. Too long is right.
3. **Rough cut.** The order works, bad sound and holes allowed.
4. **Fine cut.** Each join, each second.
5. **Picture lock.** The person says yes in writing. From here lengths do not change.
6. **Sound, colour, titles, subtitles**, in parallel.
7. **Final check, files, archive.**

Do one step for the whole film before the next. Polishing minute three before minute forty exists is wasted.

Work in reels of 10 to 20 minutes, each with its own cut list. A list is easier to read, and two reels can be worked on without mixing. At the end a master list joins the reels:

```json
{"clips": [{"file": "out/reel-1.mov", "in": 0, "out": 1043.2}, {"file": "out/reel-2.mov", "in": 0, "out": 981.6}]}
```

## A full podcast episode

1. Sync the cameras to the recorder.
2. Clean each voice alone: rumble, hum, S sounds, level (`video-sound`). Mute a microphone while its owner is silent, but leave a little room sound.
3. Cut content first: false starts, what someone asked to remove, side roads. Then `studio pauses ... --words words.json --drop um,uh` for fillers. Listen to a sample of those joins; if more than one in ten is heard, keep the fillers.
4. Cameras: whoever speaks for longer than a second and a half; the wide shot for overlaps and laughter; a reaction now and then. No shot under two seconds.
5. A cold open of 20 to 40 s: the strongest exchange. Then title, then hello.
6. Chapters: `studio chapters out/episode.mp4 chapters.txt -o out/episode-chapters.mp4`.
7. Audio version: mono or stereo at -16 LUFS is the usual habit for podcast apps; the video at -14.
8. Shorts from the finished episode: [kinds.md](kinds.md).

## A documentary

- A person wants something. Without that it is a report.
- Scenes, not statements: someone does something, and it changes something.
- Every claim has two sources in `research/sources.md`, with the date read. Archive material has a licence row each.
- Tell people what the film is about before filming them. Show quotes in their context to those quoted.
- Rebuilt scenes and AI pictures are marked on screen.
- Music under a statement tells people what to think. Try the scene without it.
- Leave room tone from each place; it mends every hole in the sound.

## A lecture, webinar or course

- Cut the first minutes of waiting, technical trouble and breaks.
- Slides: use the original file, not the filmed screen. `cover` puts each one over the voice.
- Names of students and their questions: ask, or cut and repeat the question as text.
- One file an idea, 5 to 12 minutes, each with its result first. Same opening, names and loudness for all.
- Version everything: `lesson-07-loops-v3`.

## A recorded stream or game

Find moments by a jump in voice level, chat activity if the person has the log, and the transcript. Keep a short lead before each: a reaction without its cause is noise. Check music and other people's voices for rights before publishing.

## Wedding, concert, conference

- One clock: sync everything to the longest recording. Phones stop and start, so treat each file as its own source.
- Vows, speeches and songs run whole at least once, in a separate file.
- Songs belong to someone. A private film and a public one need different answers.
- Conference: one talk a file, a lower third with name and title for the first 5 s, slides over the voice, and a two-minute film of the day.

## Cost

| | About |
| --- | --- |
| Small copies, 540 lines | 0.5 to 1 GB an hour |
| Pieces of a 1080p H.264 edit | 5 to 12 GB an hour |
| ProRes 422 HQ, 1080p, 25 to 30 frames | 80 to 100 GB an hour |
| ProRes 422 HQ, 2160p | 320 to 400 GB an hour |

`assemble` estimates its need and stops when the disk is too small. Encoding a 4K hour can take many hours on a small laptop: measure one minute first, multiply, and tell the person before starting.
