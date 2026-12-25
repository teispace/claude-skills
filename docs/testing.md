# What was tested, and what was not

State of version 0.1.0, 2026-12-26. Tests used short clips made by ffmpeg, on a Mac with an M2 Pro (macOS 27, ffmpeg 9.1, Node 26, Blender 5.3). Linux and Windows run in GitHub Actions; see the last run there for the current state.

## Run by the tests

| Part | How |
| --- | --- |
| `studio` commands | `tests/test_studio.py`: real files in, results measured. Studying a clip with known cuts and a known tempo, removing pauses, assembling, mixing, captions, checking, exporting, projects, licences |
| Cutting | `tests/test_editing.py`: each frame of the test clips has its own grey, so a frame too many or too few shows. Joins, dissolves, covers, speed, reverse, films in parts, matching of two recordings, export of timelines. OpenTimelineIO reads the exported file in GitHub Actions |
| `social.py` | `tests/test_social.py`: all eleven networks against a pretend server on the same computer: what is sent, in which order, no sending without approval or after a change, no second sending after a broken line, no keys in the output |
| `page_audit.py`, `table.py`, `contrast.py` | `tests/test_tools.py`: made-up pages, tables and colours with known faults |
| Browser scenes | Rendered in Chromium, and the colour of single pixels compared |
| Blender | One still, only where Blender is installed. Not in GitHub Actions |
| Speech | The computer's own voice. ElevenLabs against a small server that imitates its answer |
| Every `ffmpeg` line in the skills | `tests/test_docs.py` runs them on made-up clips. Lines that need a part this ffmpeg lacks are skipped and counted |
| Every line for one of our scripts in the skills | The command and its options exist |
| The files themselves | `tools/validate.py`: format, sizes, links, evals, private paths and keys |

## Run by hand

- [The example film](../examples/slow-bread): the wide film in full, from Blender, three.js and HTML, and looked at in strips of frames. The tall one only as stills. Two small changes made after that have not been rendered; its README names them.
- Adding the marketplace and installing the plugin with `claude plugin`.

## Not tested

Written from the makers' own pages, and not run by us:

- Remotion, HyperFrames, GSAP, Lottie, Manim, Skia
- Whisper and its relatives, WhisperX, auto-editor, PySceneDetect, yt-dlp, rembg, Demucs, Real-ESRGAN, Kokoro, Chatterbox
- ElevenLabs with a real key: speech, music, effects, and its MCP server
- AI video services
- Blender's MCP servers, Playwright's, and the others in the list
- Burning subtitles with libass, stabilising, and turning HDR into SDR: the ffmpeg on the test computer lacks these parts
- In `video-3d`: the Blender code for uneven roughness, light maps, text and listing names, and Cycles. The other parts were used in the example film
- Exported timelines in Premiere, Resolve or Final Cut
- **Any social network with a real account.** The requests follow the networks' own pages, read on 2026-12-26. Expect that some detail differs in life
- The MCP servers of Buffer, Postiz and others
- The skills of content-studio, dev-studio, design-studio and work-studio as a whole, on real jobs. Their scripts are tested; their advice is experience and reading
- The diagrams in `diagram-draw` on GitHub
- Uploading to any platform. Limits come from their help pages, with dates
- Listening. Sound was measured, never judged by ear
- The evals in `plugins/*/evals`. They start real sessions and cost usage, so they are run by a person. So whether Claude picks the right skill has not been measured yet

If you ran one of these, a pull request that moves it up with date and version helps everyone.
