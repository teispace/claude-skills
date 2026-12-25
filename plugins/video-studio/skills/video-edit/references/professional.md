# Working like a post house

For paid work, teams, and films that others will have to open again.

## Contents

- [Names and versions](#names-and-versions)
- [Review](#review)
- [Colour](#colour)
- [Moving between programs](#moving-between-programs)
- [Quality control](#quality-control)
- [Accessibility](#accessibility)
- [People and private data](#people-and-private-data)
- [Archive](#archive)

## Names and versions

`project_film_what_v03_2026-12-25.mov`. Small letters, no spaces, no "final". A version that someone else has seen never changes: make the next. Keep a line for each in `review/versions.md`: number, date, what changed, who saw it.

## Review

1. Send one file with the version burned in or in its name, and say what to look at: "story only, colour and sound are rough".
2. Collect notes in one list with a time each. Two people who disagree must agree first; do not choose for them.
3. Answer every note: done, done otherwise and why, not done and why.
4. Limit the rounds in the agreement. Two for the rough cut and one for the fine cut is common.
5. Picture lock and final approval in writing.

## Colour

Order: correct each clip, match clips within a scene, then a look for all.

1. One reference frame for each scene, chosen with the person.
2. Measure: `studio study clip.mp4` gives light and main colours. Skin is judged by eye, on a calibrated screen if the job is paid for it.
3. Exposure, then white, then contrast, then colour strength. One at a time.
4. Log or RAW footage: convert to Rec. 709 first with the camera maker's LUT, in `filter` as `lut3d=file.cube`, then correct.
5. Look at all clips of a scene on one sheet. The one that stands out is wrong.
6. Deep work, moving masks and HDR grading belong in Resolve. Send the cut list with `studio export`.

`studio` works in Rec. 709 SDR from end to end. An HDR delivery needs an HDR screen and a colourist.

## Moving between programs

| To | Send |
| --- | --- |
| Resolve, Premiere | `.otio`, the footage in the same folders, a reference film |
| Final Cut Pro | `.fcpxml` and the same |
| Anything old | `.edl`, one picture track |
| Sound studio | The locked picture with burned-in time, the voices, music and effects as separate WAV files with the same length and start, and two seconds of beep before the start if they ask |
| Colourist | The locked cut as `.otio` or `.edl`, originals with a second of spare material on each side |

Always send a reference film. When the other side disagrees with it, the timeline is wrong.

## Quality control

Someone who did not make it watches it once without stopping and once with the list:

- `studio check` for the platform or station
- each join on a sheet; the first and last ten frames
- names, dates, prices, spelling, in each language
- lips at the start, middle and end
- sound on headphones, on a phone and quietly
- flashing: no more than three flashes in any second (WCAG 2.2, 2.3.1). Television in some countries demands a certified test; ffmpeg's `photosensitivity` filter is not that test.
- licences, releases, credits
- the uploaded version, seen on the platform, before it goes public

## Accessibility

- Subtitles that were read by a person, with speakers and sounds that matter
- Words on screen also spoken, or in a description of the picture (WCAG 2.2, 1.2.5)
- Contrast of text at least 4.5 to 1, 3 to 1 when large
- Nothing told by colour alone
- A transcript on the page

## People and private data

- A signed release for each recognisable person in advertising; a parent's for a child.
- Hide number plates, addresses, screens, badges and faces of people who did not agree.
- Interviews and medical, legal or children's material: ask before sending any of it to an online service, also for transcription. Local tools exist for each step.
- Delete footage when the agreement says so, and write down that it was done.

## Archive

Keep: originals, project folder without `work/`, fonts and their licences, music with its paperwork, ProRes master with and without titles, voices, music and effects as separate files, all delivered files, `licences.csv`, a text file saying how to build it. Two copies in two places. Open one a year later.
