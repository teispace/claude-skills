# video-studio

Ten skills that take a video from brief to upload: studying samples, storyboard and beat grid, motion graphics, Blender and three.js, footage and rights, editing, sound, captions, checks and delivery. They share one command line that needs only Python 3.9 and ffmpeg.

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install video-studio@teispace
```

Then ask for what you want: "make a 20 second launch film for our app", "cut this interview to five minutes", "why does TikTok refuse this file?"

Graphics also need Node 22 and a Chromium browser. 3D needs Blender. ElevenLabs is optional, reads its key from `ELEVENLABS_API_KEY`, and is never called without your yes.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
