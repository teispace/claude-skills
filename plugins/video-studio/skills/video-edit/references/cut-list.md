# The cut list

One JSON file describes the whole edit. Any length works: pieces of at most a minute are made one by one and kept, so a stopped job carries on and a changed line makes only its own piece again.

## Contents

- [A full example](#a-full-example)
- [The film](#the-film)
- [Clips](#clips)
- [Covers, overlays and sounds](#covers-overlays-and-sounds)
- [Making it](#making-it)
- [Several cameras](#several-cameras)
- [Heavy footage](#heavy-footage)
- [Another editor](#another-editor)

## A full example

```json
{
  "fps": 25, "width": 1920, "height": 1080,
  "sources": {
    "wide":  {"file": "raw/cam-a.mp4", "offset": 0},
    "close": {"file": "raw/cam-b.mp4", "offset": -12.418, "rate": 1.00001},
    "mic":   {"file": "raw/recorder.wav", "offset": 3.052}
  },
  "sound": "mic",
  "clips": [
    {"file": "assets/title.png", "out": 3, "fade_in": 0.5, "move": {"from": [0.5, 0.5, 1], "to": [0.5, 0.4, 1.08]}},
    {"source": "wide", "in": 61.2, "out": 74.0, "dissolve": 0.6, "note": "her first answer"},
    {"source": "close", "in": 74.0, "out": 81.5, "note": "same moment, closer"},
    {"file": "raw/street.mp4", "in": 4, "out": 9, "speed": 0.5, "lead": 0.4, "gain": -8},
    {"colour": "black", "out": 1.5}
  ],
  "cover":   [{"file": "broll/shot/hands.mp4", "in": 2, "out": 5, "at": 9.4, "note": "over the cut"}],
  "overlay": [{"file": "work/name-title.mov", "at": 4.5}, {"file": "brand/logo.png", "at": 0, "out": 40, "width": 0.08, "x": 0.96, "y": 0.05, "opacity": 0.8}],
  "sounds":  [{"file": "audio/music/theme.wav", "at": 0, "out": 40, "gain": -14, "duck": true, "fade_out": 3}]
}
```

Paths are relative to the list. All times are in seconds.

## The film

| Field | Meaning |
| --- | --- |
| `fps` | Frame rate. `29.97`, `23.976` and `"30000/1001"` are kept exactly. Default: the first clip's. |
| `width`, `height` | Size. Default: the first clip's. |
| `fit` | How clips of another shape fill the frame: `fill` crops, `pad` adds bars, `blur` puts a blurred copy behind |
| `sources`, `sound` | Files on one shared clock, and the one whose sound is used |

## Clips

They follow each other. Each needs `in` and `out`, and one of `file`, `source` or `colour`. A picture file or a colour needs only `out`, its length.

| Field | Does |
| --- | --- |
| `speed` | 0.1 to 20. The voice keeps its pitch. |
| `reverse` | Plays backwards |
| `dissolve` | Seconds of cross-fade from the clip before. Film length does not change; both files need spare material around the cut. |
| `transition` | With `dissolve`: any `xfade` name, such as `fade`, `fadeblack`, `wipeleft`, `slideup`, `circleopen` |
| `lead` | The sound of this clip starts this much **before** its picture. Negative: the earlier sound runs on into it. |
| `gain`, `mute` | Volume in dB, or silence |
| `audio_filter`, `filter` | Any ffmpeg audio or picture filter for this clip |
| `x`, `y`, `fit` | Where the crop sits, 0 to 1, and how it fits |
| `move` | A slow push or pan: `[x, y, zoom]` at the start and at the end |
| `fade_in`, `fade_out` | From and to black, with the sound |
| `hdr` | `"keep"` to use HDR pixels as they are |
| `note` | Why this clip is here. Always write it. |

## Covers, overlays and sounds

These need `at`, the second in the film at which they start.

- **`cover`** replaces the picture and leaves the sound: cutaways over a voice, reactions, jokes. Two covers may not overlap.
- **`overlay`** lies on top: a logo, a lower third, a sticker. PNG, a `.mov` with transparency, or numbered frames such as `work/title/f%05d.png`. `width` is a share of the frame; without it the overlay fills the frame. `fade_in` and `fade_out` fade the transparency.
- **`sounds`**: music and effects. `duck: true` makes one give way while somebody speaks. For a film built on a beat grid use `studio mix` instead (`video-sound`).

## Making it

```bash
studio assemble cut.json --check -o out.mp4            # reads it, shows the timeline, makes nothing
studio assemble cut.json -o review/v1.mp4
studio assemble cut.json -o review/part.mp4 --from 60 --to 95
studio assemble cut.json -o out/master.mov --codec prores --tidy
```

It stops before it starts if a file is missing, a time lies outside a clip, a dissolve has no spare material, or the disk is too small.

## Several cameras

```bash
studio sync raw/recorder.wav raw/cam-a.mp4 raw/cam-b.mp4 -o work/cut.json
```

It compares the sound of the files, finds the offset of each to a few milliseconds, and measures drift when they overlap for more than five minutes. "NOT SURE" means: check by eye at a clap or a hard consonant. It needs sound on every camera. Then use `source` in the clips. `in` and `out` count on the clock of the **first** file, so changing camera means changing one word. Look at lips near the start, the middle and the end.

## Heavy footage

```bash
studio proxy raw -o work/proxies
studio assemble cut.json -o review/v1.mp4 --proxies work/proxies
```

Half-size versions from small copies. Leave `--proxies` out for the final version.

## Another editor

```bash
studio export cut.json -o film.otio     # DaVinci Resolve, Premiere Pro
studio export cut.json -o film.fcpxml   # Final Cut Pro, DaVinci Resolve
studio export cut.json -o film.edl      # nearly everything, one picture track
```

Cuts, order, speed, dissolves, covers, music and names travel. Crops, colour, moves and fades must be made again there. In Resolve: File, Import, Timeline. *Our tests check that the files are well formed and that OpenTimelineIO reads the `.otio`. They have not been opened in the three programs.*
