# What was tested, and what was not

State of version 0.1.0, 2026-12-25. Tests used short clips made by ffmpeg, on a Mac with an M2 Pro (macOS 27, ffmpeg 9.1, Node 26, Blender 5.3). Linux and Windows run in GitHub Actions; see the last run there for the current state.

## Run by the tests

| Part | How |
| --- | --- |
| `studio` commands | `tests/test_studio.py`: real files in, results measured. Studying a clip with known cuts and a known tempo, removing pauses, assembling, mixing, captions, checking, exporting, projects, licences |
| Browser scenes | Rendered in Chromium, and the colour of single pixels compared |
| Blender | One still, only where Blender is installed. Not in GitHub Actions |
| Speech | The computer's own voice. ElevenLabs against a small server that imitates its answer |
| Every `ffmpeg` line in the skills | `tests/test_docs.py` runs them on made-up clips. Lines that need a part this ffmpeg lacks are skipped and counted |
| Every `studio` line in the skills | The command and its options exist |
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
- Uploading to any platform. Limits come from their help pages, with dates
- Listening. Sound was measured, never judged by ear
- The evals in `plugins/video-studio/evals`. They start real sessions and cost usage, so they are run by a person. So whether Claude picks the right skill has not been measured yet

If you ran one of these, a pull request that moves it up with date and version helps everyone.
