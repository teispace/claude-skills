# The project folder

## Contents

- [Where things go](#where-things-go)
- [beats.json](#beatsjson)
- [Scenes](#scenes)
- [Naming](#naming)
- [Many videos, much footage](#many-videos-much-footage)
- [Versions and notes](#versions-and-notes)
- [Backing up](#backing-up)
- [When something goes wrong](#when-something-goes-wrong)

## Where things go

| Folder | Holds | Rule |
| --- | --- | --- |
| `brand/` | Logos, fonts, colours, the words the brand uses | The real files. Never redraw a logo. |
| `samples/` | Videos to learn from; `samples/studies/` holds what was found | Never used in the film |
| `raw/` | Camera and screen recordings | Never changed, renamed or deleted |
| `broll/shot`, `stock`, `generated` | Supporting footage by where it came from, because rights differ | Row in `licences.csv` |
| `audio/voice`, `music`, `effects` | Sound | Row in `licences.csv` |
| `assets/images`, `screens`, `3d`, `fonts` | Pictures and models | Row in `licences.csv` |
| `research/` | Notes with sources and dates | |
| `videos/NAME/` | One video | |

Inside a video, `scenes/`, `storyboard.md`, `beats.json`, `voice.json` and `captions/` are the source. `work/` can be made again. `review/` holds looks. `out/` holds finished files only.

## beats.json

The only place where times are written. Every time is a whole frame from the start of the film.

```json
{
  "fps": 60, "bpm": 120, "beat_frames": 30, "length": 1800,
  "shapes": {"16:9": {"width": 1920, "height": 1080}, "9:16": {"width": 1080, "height": 1920}},
  "scenes": [
    {"name": "open", "in": 0, "out": 240, "engine": "html", "source": "scenes/open/index.html"},
    {"name": "street", "in": 240, "out": 480, "engine": "footage", "source": "raw/street.mp4", "start": 12.5, "fit": "fill", "x": 0.4},
    {"name": "titles", "in": 0, "out": 480, "engine": "html", "source": "scenes/titles/index.html", "layer": true}
  ],
  "words": [{"text": "Made by hand", "in": 60, "out": 180}],
  "voice": [{"file": "audio/voice/film/open.mp3", "at": 45}],
  "sounds": [{"file": "audio/effects/thud.wav", "at": 240, "gain": -4}],
  "music": {"file": "audio/music/track.wav", "gain": -8, "from": 0, "fade": 1.5}
}
```

- A beat must be a whole number of frames, or cuts drift against the music. At 60 fps: 100, 120 and 150 bpm work. At 30 fps: 100, 120 and 150. At 24 fps: 96, 120 and 144. `studio beats` refuses others and names the nearest.
- Scenes follow each other without gaps or overlaps. A move shared by two scenes belongs to one of them. A `layer` lies over the others and has a transparent background.
- Files are found from the video's folder first, then from the project's.
- `studio beats check` finds gaps, scenes off the beat, missing files and words that leave before they can be read.

## Scenes

| Engine | Draws from | Gets |
| --- | --- | --- |
| `html` | A page with `window.seek(seconds, frame)`, or plain CSS animation | `window.studio`: fps, beat_frames, frames, width, height, words, draft |
| `blender` | A Python file using `_lib/studio_blender.py` | The same, from `studio.job()` |
| `footage` | A clip; `start` in seconds, `speed`, `fit`, `x`, `y` | |
| `command` | Any program that writes `f00000.png`, `f00001.png` and so on into `{out}` | `{width}`, `{height}`, `{fps}`, `{count}` |

Frames are kept in `work/frames/SIZE/SCENE/`. A scene is drawn again when a file in its folder, in `scenes/_lib/`, its words or its length changes. Files in `assets/` are not watched: after changing one, delete the scene's frame folder.

## Naming

- Small letters, digits and hyphens: `price-list`, not `Price List FINAL 2`.
- Scenes are named for what is seen: `kettle`, not `scene-3`. Order lives in `beats.json`.
- Keep the camera's own file names in `raw/`; describe clips in the catalogue.
- Finished files: `name-preset.mp4`, made by `studio deliver`.

## Many videos, much footage

1. Copy cards into `raw/DATE-PLACE/`. Compare sizes before wiping a card.
2. `studio catalog raw`. It can be run again; only new files are read.
3. Read `catalog.md`, look at the sheets, and write a short list of the best clips with times into `research/selects.md`.
4. Make proxies for heavy files, into `work/`, and keep the original's name.
5. Share what repeats: fonts and colours in `brand/`, scene helpers in each video's `scenes/_lib/`.

For large jobs, work through footage in batches and write down what was found after each. Do not try to keep a hundred clips in mind.

## Versions and notes

Name looks `v1`, `v2` in `review/`. After each, write the notes that came back into `review/notes.md`: time, what, done or not. Mark an approved still with its date; it does not change without a new yes.

With git, commit `scenes/`, the JSON and Markdown files, and `licences.csv`. The project's `.gitignore` leaves large files out.

## Backing up

`raw/`, `brand/` and `audio/voice/` cannot be made again. Keep a second copy on another disk before editing. Ask whether there is one.

## When something goes wrong

| Message or sign | Cause | Do |
| --- | --- | --- |
| "The browser closed" | Out of memory | `--workers 1`, or a smaller size |
| "The page has errors" | A missing file or a script error; the first line names it | Open the page in a browser and look at its console |
| A frame is empty | Something is still loading | Set `window.ready` to a promise that ends when it is loaded |
| Movement jumps | The page uses its own clock, `Math.random` or `Date` | Take everything from the time given to `seek` |
| Colours differ between players | Tags are missing | `studio check`, and deliver with `studio deliver` |
| Old picture after a change | The change was in `assets/` | Delete the scene's folder in `work/frames/` |
| Fonts differ on another computer | A system font was used | Put the font file into `assets/fonts/` and load it with `@font-face` |
