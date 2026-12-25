# Whole jobs

One request, a finished set. Each plan says what goes in, which steps run, what the person decides, and what comes out. Do every step yourself except the ones marked **person**.

## Contents

- [How to run any of them](#how-to-run-any-of-them)
- [Promo set](#promo-set)
- [Podcast episode and its clips](#podcast-episode-and-its-clips)
- [A long video into a month of shorts](#a-long-video-into-a-month-of-shorts)
- [YouTube video](#youtube-video)
- [Brand edit from existing footage](#brand-edit-from-existing-footage)
- [Adverts to test](#adverts-to-test)
- [Course](#course)
- [Event](#event)
- [Product in 3D](#product-in-3d)
- [Sizes, quality and which to choose](#sizes-quality-and-which-to-choose)
- [Naming the results](#naming-the-results)

## How to run any of them

1. `studio doctor`, then the brief: at most five questions, each with your own answer ready.
2. Show **one page**: the plan below with their names in it, the list of files they will get, time, cost, and what you need from them. One yes starts the work.
3. Work without asking again, except for money, rights, anything published, and the two looks marked **person**.
4. Look at frames yourself after each step and mend faults before showing.
5. Give everything at once in `out/`, with a short list of what to listen to.

If something is missing, use a clear stand-in, list it, and go on. Do not stop a job for a missing logo.

## Promo set

**In:** a website or product, a logo, a sentence. **Out:** 30 s in 16:9, 9:16 and 1:1; a 15 s and a 6 s version; subtitles; thumbnail; master.

1. Read the site, take real screens (`video-footage`), brand colours and fonts into `brand/`.
2. Idea, script, storyboard, grid (`video-story`). **Person: yes to the storyboard.**
3. One finished still a scene, all in one picture. **Person: yes to the look.**
4. Build the scenes (`video-motion`, `video-3d`). `studio render --draft`, look, then final.
5. Placeholder rhythm with `studio fx`; voice and music when chosen and paid for (`video-sound`). Mix.
6. Recompose for 9:16 and 1:1 with `render --shape`. The 15 and 6 s versions are their own storyboards from the same scenes.
7. Captions, `studio check`, `studio deliver --for youtube shorts reels tiktok linkedin square master`.

## Podcast episode and its clips

**In:** camera files and voice tracks. **Out:** the episode for YouTube, a sound file, chapters, subtitles, transcript, five shorts, titles and description.

1. `studio catalog`, `studio proxy`, `studio sync` with the recorder first.
2. Transcript with speakers. List what to remove and why. **Person: yes to the removals.**
3. Clean the voices, take out pauses and fillers, choose cameras, write the cut list.
4. Cold open, title, body, end. `assemble` with proxies, look at the joins, then in full.
5. Chapters, subtitles with `captions retime`, `deliver --for podcast youtube`.
6. Rank ten moments; offer five. **Person: chooses.** Cut each tall, captions on, checked with `studio safe`.

## A long video into a month of shorts

**In:** one or more long videos. **Out:** 12 to 20 clips, each with a first line, caption and a day.

1. One transcript for each source.
2. Candidates in a table: time, first line, why it stands alone, who it is for, score from 1 to 5 for complete, surprising, useful. Drop everything under 4. Twelve good ones beat thirty.
3. **Person: strikes out.**
4. One cut list each. The crop follows the speaker; split the clip when the head moves.
5. One caption style, one end card, different first frames.
6. `studio deliver --for shorts reels tiktok`. The posts themselves: the `social-studio` plugin in this marketplace, or a table of texts and days.

## YouTube video

**In:** a talk to camera, screen recordings, or only a topic. **Out:** 1080p or 4K film, thumbnail, three titles, description, chapters, subtitles, two shorts.

1. What is the promise of title and thumbnail? Write those first; the film keeps that promise in its first 30 s.
2. Script or paper edit. Cut, cover joins, zoom to what matters, a change of picture where the thought changes.
3. Chapters under the rules `studio chapters` checks.
4. Thumbnail: a real still or a composed picture, at most four words, looked at in the size of a stamp.
5. `deliver --for youtube` or `youtube-4k`. Upload as private first. **Person: publishes.**

## Brand edit from existing footage

**In:** a folder of old films and clips. **Out:** a 45 to 90 s film and its short versions.

1. `studio catalog`; read all sheets; mark the best twenty shots with a reason.
2. Check who owns them, who is in them and whether the music may be used again.
3. One line of thought across them: a word, a gesture, a colour that passes from shot to shot.
4. Cut to one piece of music, keep three real sounds. Match colour to one frame.
5. **Person: yes to the cut.** Then titles, logo end, shapes, files.

## Adverts to test

**In:** product, audience, offer, proof. **Out:** three openings times two bodies, in 9:16 and 1:1.

1. Read the platform's ad rules and the law for the product; health, money and children have more.
2. Three openings that differ in idea, not in colour: problem, result, question.
3. Same body, same end. Files named `opening-a_body-1_9x16`.
4. A note on what each version tests and which number would decide.

## Course

**In:** slides, notes or raw lessons. **Out:** lessons of 5 to 12 min, all alike, subtitles, exercises, a contents page.

1. Aim of each lesson in one sentence. Cut what serves none.
2. Make lesson one completely. **Person: yes.** It is the pattern for all others.
3. The rest in batches, with the same `brand/`, loudness and names.
4. Chapters or one idea a file; transcript for each; a check over the whole set for level and spelling.

## Event

**In:** cards from several cameras and phones. **Out:** the main film, 60 s for social media, each speech or talk whole, a folder of the best stills.

1. Copy, `catalog`, `sync` to the longest recording.
2. Ten best moments with times; music chosen. **Person: names people who must or must not appear.**
3. Talks first, because they are simple. Main film, then the short one from it.

## Product in 3D

**In:** the real product, drawings or a model. **Out:** a turntable, three close shots, a 15 s film, stills with transparent ground.

1. Real sizes and photographs from every side. Do not guess the back.
2. Grey model, light, camera. **Person: yes to form and angle.**
3. Material next to a photograph of the real one.
4. Measure one frame, multiply, say the time. Render in parts; resume.

## Sizes, quality and which to choose

| For | Preset | Size | Notes |
| --- | --- | --- | --- |
| YouTube | `youtube` | 1920x1080 | Use `youtube-1440p` or `youtube-4k` only if the film was made that large |
| Shorts, Reels, TikTok, Stories | `shorts` `reels` `tiktok` `stories` | 1080x1920 | Each covers other parts of the frame: `studio safe` |
| Feeds | `square`, `feed` | 1080x1080, 1080x1350 | Work without sound |
| LinkedIn, X, Threads | `linkedin` `x` `threads` | as listed | Length limits differ by account |
| Website | `web` | 1280x720 | Small, no sound needed |
| Television | `broadcast`, `broadcast-us` | 1920x1080 | Ask for the station's sheet |
| To keep | `master` | as made | ProRes |

Frame rate: 24 or 25 for film feeling, 30 for screens and talk, 50 or 60 for sport, games and fast graphics. Never change it at the end. `studio deliver --list` shows sources and what is uncertain.

## Naming the results

`out/name-youtube.mp4`, `name-shorts.mp4`, `name.srt`, `name-thumbnail.png`, `name-master.mov`, and `out/READ-ME.txt` with length, size, place, title, description, credits and what is still open.
