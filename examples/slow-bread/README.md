# Slow bread

A ten second film for an invented bakery, made on 2026-12-25 with the skills in this repository. It shows how one thing can carry a film through three tools.

| Scene | Tool | Look at |
| --- | --- | --- |
| [dough](videos/opening/scenes/dough/scene.py) | Blender, EEVEE | A fall that lands on the beat; flour that slows down in the air; a board that becomes the night |
| [stars](videos/opening/scenes/stars/index.html) | three.js | The last frame of Blender is the first picture here, so the join cannot be seen |
| [lamp](videos/opening/scenes/lamp/index.html) | HTML | The same night, from [a file both scenes share](videos/opening/scenes/_lib/night.js), until the light goes on |

The plan is in [the storyboard](videos/opening/storyboard.md), and all times are in [beats.json](videos/opening/beats.json).

## Render it

You need Blender, Node 22, a Chromium browser and ffmpeg. `studio` stands for `python3 ../../plugins/video-studio/skills/video-studio/scripts/studio.py`, with the path from where you are.

```bash
mkdir -p assets/lib work && (cd work && npm pack three@0.188.0 && tar xzf three-0.188.0.tgz)
cp work/package/build/three.module.js work/package/build/three.core.js assets/lib/
studio fx all -o audio/effects

cd videos/opening
studio render --still 89 && cp review/still-00089-1920x1080.png ../../assets/images/dough-end-wide.png
studio render --shape 9:16 --still 89 && cp review/still-00089-1080x1920.png ../../assets/images/dough-end-tall.png
studio mix
studio render
studio render --shape 9:16
```

The type is Georgia, or another serif where that is missing. For a real film, put the font file into `assets/fonts/`.

## What looking at frames changed

- The flour looked like popcorn. The grains were made smaller and twice as many.
- A strip of single frames showed that the dough slowed down before it landed, because the formula for the fall was turned around.
- A grey band at the top was the sky above the horizon. The sky is now as dark as the far end of the board.
- The word "Slow" touched the moon while it moved aside. The words now wait for it.

The last two changes, to the sky and to the timing of the words, were made after the last full render and have not been rendered yet. Nobody has judged the sound by ear; it was only measured.
