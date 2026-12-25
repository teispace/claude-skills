# Music and effects

## Contents

- [Finding music](#finding-music)
- [Briefing](#briefing)
- [AI music](#ai-music)
- [Cutting music](#cutting-music)
- [Finding effects](#finding-effects)
- [What to put where](#what-to-put-where)
- [AI effects](#ai-effects)

## Finding music

Search by tempo, instruments and shape, not by "inspiring corporate". Try each candidate under the moving storyboard from the start, not from its best part. Three candidates are enough. Free sources with clear licences: the YouTube Audio Library (for YouTube), Free Music Archive and Incompetech (each track its own licence, usually with credit), Pixabay. Read `rights.md` in `video-footage` on music.

## Briefing

For a person or a model alike:

> 30 seconds, 120 bpm, one dry kick and a plucked string, D minor. 0 to 8 s: only the string. 8 to 20: kick enters, room for a voice between 300 and 3,000 Hz. 20 to 24: everything stops except one held note. 24 to 30: one warm chord that rings out. No vocals. Not epic.

Times come from `beats.json`.

## AI music

Terms matter more here than anywhere. As read on 2026-12-25, ElevenLabs' music terms limit the smaller plans to individuals or small companies by number of employees, and leave film, television, radio and large games out of every plan but the enterprise one. Prompts may not name artists or songs. Other services have their own limits. Read the current terms with the exact use in mind, then write plan and date into `licences.csv`.

The interface: `POST https://api.elevenlabs.io/v1/music` with `prompt`, `music_length_ms` (3,000 to 600,000), `model_id` (`music_v2_5` was the newest), `force_instrumental`. It costs credits: ask first. Make the piece a little longer than the film and cut it.

Generated tracks often have no clear bars. Measure the tempo before relying on it.

## Cutting music

- Cut on the first beat of a bar. A bar of four at 120 bpm is 2 s.
- Join two parts with a crossfade of 10 to 30 ms on a drum, longer on held notes.
- To shorten, take out whole phrases of four or eight bars.
- Keep the real ending and remove from the middle.

```bash
ffmpeg -i in.wav -filter_complex "[0:a]atrim=0:2,asetpts=PTS-STARTPTS[a];[0:a]atrim=3:5,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.02:c1=tri:c2=tri[o]" -map "[o]" out.wav
```

## Finding effects

Record them: a phone, a table, paper, a cup, keys. Ten minutes give a set nobody else has. Otherwise Freesound (each file its own licence: CC0, CC BY or not commercial), Pixabay, or a paid library.

## What to put where

| Picture | Sound | Peak on |
| --- | --- | --- |
| Lands | Low thud, short material sound | Contact |
| Quick move across | Air, 0.3 to 0.6 s | Fastest frame |
| Button | Soft click, not louder than -12 dB | Press |
| Text by word | Usually nothing; at most a tick on the first | |
| Counting number | Fine ticks that slow down, one tone at the end | Final value |
| Something becomes something else | The two sounds crossing | Middle frame |
| Before the big moment | A rise over 1 to 2 s, then **nothing** for 4 to 10 frames | The moment |
| Logo | One chord or bell, tail of 1 to 2 s | Rest position |
| Place | Room tone or street, very low, for the whole scene | |

Vary repeated sounds by 1 or 2 dB and a few percent of speed. Give near things dry sound and far things more room.

## AI effects

`POST https://api.elevenlabs.io/v1/sound-generation` with `text`, `duration_seconds` (0.5 to 30), `loop`, `model_id` (`eleven_text_to_sound_v3`). Describe source, material, place and distance: "a heavy cardboard box dropped on a wooden floor, close, dry, small room". It costs credits: ask first, and check that the plan allows the use.
