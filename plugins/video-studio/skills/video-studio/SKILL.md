---
name: video-studio
description: Plans and runs any video job from brief to upload - promos, launch and brand films, explainers, documentaries, podcasts with clips, courses, product films, reels, YouTube. Use when someone asks to make, produce or plan a video or a whole set, to set up or continue a video project, to organise footage, to choose between video tools or MCP servers, or to see what their computer can render.
license: MIT
compatibility: Needs Python 3.9+ and ffmpeg. HTML scenes also need Chrome, Edge or Chromium and Node 22+.
---

# Video studio

This skill runs the job. Nine others hold the craft. Each works alone; this one puts them in order.

| Skill | For |
| --- | --- |
| `video-study` | Learning from sample videos, frame by frame |
| `video-story` | Idea, script, storyboard, beat grid, still pictures, moving storyboard |
| `video-motion` | Motion graphics, moving type, charts, product screens |
| `video-3d` | Blender and three.js |
| `video-footage` | Getting material: stock, downloads, screen capture, AI pictures and clips, cut-outs, rights |
| `video-edit` | Cutting real footage: talks, podcasts, shorts, events, colour |
| `video-sound` | Voice, music, effects, mix, loudness |
| `video-captions` | Transcripts, subtitles, translation |
| `video-deliver` | Final checks, upload files, other shapes, handing over |

Load the one a step needs, when it needs it. Do not load all of them.

## Rules that hold for every job

1. **Look at what you made.** Open the frames. A command that ended well says nothing about the picture. After each scene, view stills from its start, middle and end, and a strip of its fastest move.
2. **You cannot hear.** Measure loudness and timing, then say plainly that a person has to listen.
3. **Ask before spending.** No paid voice, picture, clip or music without a yes to that cost. State the amount and the provider.
4. **Only use what may be used.** Every clip, font, sound, model and picture not made here gets a row in `licences.csv` on the day it arrives. Samples are studied and never cut into the result.
5. **No one's voice or face without their consent.** Not for a draft either.
6. **Invent nothing.** Prices, numbers, quotes, customers and features come from the person or from a source you can name.
7. **Never change originals.** `raw/` is read-only. Edits go to `work/`.
8. **Say what was not checked.** Untested, unheard, unsure: write it in the report.

## The tools

`studio` below, and in the other nine skills, stands for:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/studio.py"
```

Set it once a session: `studio() { python3 "/full/path/scripts/studio.py" "$@"; }`. On Windows use `py` or `python` for `python3`. If `${CLAUDE_SKILL_DIR}` was not replaced with a path, the scripts are in this skill's own folder. `studio --help` lists the commands and `studio COMMAND --help` explains one. They need nothing but Python and ffmpeg, keep finished work, and exit with an error when something is wrong.

## 1. Pick the lane

Match the process to the job. A long process on a small job is as wrong as no process on a large one.

| Lane | When | Steps |
| --- | --- | --- |
| **Quick** | One clip, one change, under about 20 s, no spending: trim, caption, convert, a title card, a GIF | Do it, look at it, `studio check`, report. No project folder. |
| **Standard** | A finished piece up to about 90 s, or an edit of real footage | Brief, storyboard, one approval, build, sound, check, deliver |
| **Film** | A brand or launch film, many scenes, 3D, paid material, several languages or shapes, or a series | Everything below, with an approval at each gate |

Say which lane you chose and why, in one line. If the person says "just make it", choose sensible answers, list them, and go on; still ask before spending or publishing.

## 2. Take the brief

Read what is there first: files, website, brand guide, earlier messages. Then ask only what changes the work, in one message, at most five questions, each with your suggested answer:

- Who watches it, where, and what should they do or feel after it?
- What is the one thing to remember?
- How long, which shapes, which languages?
- What material exists, and who owns it?
- Is there a sample they like, and what do they like about it?
- What may be spent? Who approves? When is it due?

Then look up the type of video in [references/types.md](references/types.md). It gives the usual shape, length and pitfalls of twenty kinds.

**If they want a whole set** (a promo in all shapes, a podcast with clips, a course, a month of shorts), follow the matching plan in [references/workflows.md](references/workflows.md). It leaves the person two or three decisions and gives every file at the end.

## 3. Know the computer

```bash
studio doctor
```

It tries each encoder instead of trusting a list, and suggests worker count, preview size, final size and 3D engine. Believe its warnings: low disk stops a render halfway, low memory kills the browser. Details, costs of each kind of render, and cloud options: [references/machine.md](references/machine.md).

## 4. Set up the project

```bash
studio new my-project
cd my-project
studio add launch-film --shape 16:9 --also 9:16 --fps 60 --bpm 120 --seconds 30
```

One project holds one shared library and any number of videos. Put each file where it belongs before using it:

```text
brief.md  licences.csv  studio.json
brand/  samples/  raw/  research/
broll/{shot,stock,generated}/  audio/{voice,music,effects}/  assets/{images,screens,3d,fonts}/
videos/launch-film/
  storyboard.md  beats.json          the plan, and the only place with times
  scenes/  captions/                 what the film is made from
  review/  work/  out/               looks, remakeable files, finished files
```

For a folder of footage, `studio catalog raw` writes an index with length, size, sound, duplicates and one contact sheet a clip. Read the index and the sheets instead of opening clips one by one. The whole layout, the fields of `beats.json`, naming, and work across many videos: [references/project.md](references/project.md).

## 5. Choose the tools

Choose by what each scene is made of. One film can mix engines; frames join cleanly because every scene renders to numbered pictures.

| The scene is | Use | Skill |
| --- | --- | --- |
| Type, shapes, UI, charts, 2D | HTML with the built-in renderer; GSAP, Lottie, SVG and canvas work inside it | `video-motion` |
| Many versions from data, or a React codebase | Remotion, if its licence fits | `video-motion` |
| Ready-made blocks, and the person wants that toolkit | HyperFrames | `video-motion` |
| Real objects, light, glass, cloth, product shots | Blender | `video-3d` |
| Light 3D, particles, shaders, 3D in a page | three.js in an HTML scene | `video-3d` |
| Maths and diagrams that build up | Manim, or HTML | `video-motion` |
| Filmed or recorded | `studio assemble`, FFmpeg | `video-edit` |
| Impossible to film or draw in time | An AI clip, with approval and disclosure | `video-footage` |

The full list with licences, costs, when not to use each, and what to do when one is missing: [references/tools.md](references/tools.md). MCP servers for Adobe programs, Resolve, Blender, browsers, voices and online services: [references/mcp.md](references/mcp.md).

Use what is installed. Ask before installing anything large or global. Prefer a virtual environment inside `work/`.

## 6. Go through the gates

| Gate | Show | Made with |
| --- | --- | --- |
| 1. Idea and storyboard | One sentence, and the table with "turns into" and sound columns | `video-study`, `video-story` |
| 2. Still pictures | One finished frame a scene, in final quality | `studio render --still` |
| 3. Moving storyboard | The whole film in rough form, right timing, with the rhythm | `studio render --draft` |
| 4. Picture | The film at preview size | `video-motion`, `video-3d`, `video-edit` |
| 5. Sound | The mix, for a person to hear | `video-sound` |
| 6. Final files | Each upload file with its check | `video-deliver` |

Tick gates in `storyboard.md` with the date and who said yes. A change costs minutes at gate 1 and hours at gate 4, so do not skip ahead on a film. In the standard lane, gates 1 and 2 can be shown together and the rest at the end.

When showing work, attach the pictures or the file, say what you are unsure about, and ask one clear question.

## 7. Work so it can be continued

- `studio status` shows where every video stands. Run it first when returning to a project.
- `studio render` draws only missing or changed frames. If it stops, run it again.
- Write decisions into `storyboard.md` and `brief.md`, not only into the chat.
- One heavy job at a time. Never render while another program is compiling.
- `work/` can be deleted at any time. Do it when the person has accepted the film, and say how much space it freed.

## 8. Report

End with: where the files are; length, size and shape; what `studio check` said; what a person still has to listen to, read or approve; what each paid item cost; and which rows in `licences.csv` are open.
