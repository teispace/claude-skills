# Television, cinema and streaming

Read 25 December 2026. Every station and service has its own delivery sheet, and that sheet wins. Ask for it before editing, because frame rate and shape are decided on the first day.

## Contents

- [What to ask](#what-to-ask)
- [Loudness](#loudness)
- [Picture](#picture)
- [Tracks](#tracks)
- [Cinema](#cinema)
- [What this skill can make](#what-this-skill-can-make)

## What to ask

Size, frame rate, interlaced or not, codec and container, colour, loudness and peak, audio tracks and their order, start time code, bars and slate, title-safe area, subtitle format, clean version without text, a flash test, and who pays when it is refused.

## Loudness

| Where | Level | True peak | Source |
| --- | --- | --- | --- |
| Europe and many others, EBU R 128 | -23 LUFS, within 0.5 | -1 dBTP | [tech.ebu.ch](https://tech.ebu.ch/publications/r128) |
| United States, ATSC A/85 | -24 LKFS, within 2 | -2 dBTP | [atsc.org](https://www.atsc.org/) |
| Netflix | -27 LKFS, within 2, measured on speech | -2 dBTP | [Netflix Partner Help](https://partnerhelp.netflixstudios.com/) |
| Podcast apps | about -16 LUFS | -1 dBTP | habit, no standard |

`studio check` measures the whole programme, not speech alone. For Netflix use a meter that can.

## Picture

- Frame rate as filmed: 23.976, 24, 25, 29.97 or 50. Changing it at the end shows.
- 1080i is still asked for by some stations. ProRes or XDCAM in MXF are common.
- Keep words inside 90 percent of the width and height, or what the sheet says.
- Colours inside legal range. `studio` tags and writes Rec. 709 in video range.

## Tracks

Usual order: full mix, then music and effects without voices, for other languages. Export each as its own WAV of the same length. Add tracks to a file:

```bash
ffmpeg -i in.mp4 -i in.wav -map 0:v -map 0:a -map 1:a -c:v prores_ks -profile:v 3 -c:a pcm_s24le -timecode 10:00:00:00 station.mov
```

## Cinema

A cinema plays a DCP: JPEG 2000 pictures, 24 frames a second, 1998x1080 (flat) or 2048x858 (scope) at 2K, with 5.1 sound. [DCP-o-matic](https://dcpomatic.com) makes one from a ProRes master. Festivals often take ProRes or H.264 too. Test the DCP in a cinema before the evening. *Not tested by us.*

IMF packages for large streaming services are the work of a post house.

## What this skill can make

`studio deliver master.mov --for broadcast` gives ProRes 422 HQ at 1080 lines and -23 LUFS; `broadcast-us` gives -24. It does not make MXF, interlaced pictures, 5.1 sound, IMF or HDR.
