#!/usr/bin/env python3
"""The video-studio command line. Python 3.9 or newer and ffmpeg; nothing to install.

  doctor     what this computer can do, and the settings that suit it
  new        start a project that can hold many videos
  add        add a video to the project
  status     what each video still needs
  catalog    index a folder of footage: length, size, sound, a picture of each clip
  study      measure a sample video: cuts, tempo, movement, colour, loudness
  sheet      one picture of many moments of a video, each with its time
  strip      consecutive frames around one moment
  beats      make, change and check the beat grid (beats.json)
  render     render scenes to frames, carry on where it stopped, and join them
  fx         make simple sound effects and a placeholder rhythm, free of any licence
  voice      speak a list of lines: a free placeholder, or ElevenLabs after a yes
  mix        voice, music and effects on exact frames, with the music ducked
  sync       line up cameras and sound recorders by their sound
  proxy      small copies of heavy footage to cut with
  pauses     find the pauses in speech, or filler words, and write a cut list without them
  assemble   cut and join footage of any length from a cut list
  export     the cut list as a timeline for Resolve, Premiere or Final Cut Pro
  split      split a long file without encoding it again
  chapters   check a chapter list and put it into the file
  captions   make, retime, check and burn in subtitles
  safe       show the area the apps cover on a frame
  check      measure a finished file against what a platform asks for
  deliver    make the upload files
  licences   the register of every clip, font, sound and picture

`studio.py COMMAND --help` explains one command.
"""

import importlib
import sys

if sys.version_info < (3, 9):
    sys.exit("video-studio needs Python 3.9 or newer. This is " + sys.version.split()[0] + ".")

from studiolib import VERSION
from studiolib.core import StudioError

COMMANDS = {
    "doctor": "doctor", "new": "project", "add": "project", "status": "project", "catalog": "catalog",
    "study": "study", "sheet": "study", "strip": "study", "beats": "beats", "render": "render",
    "fx": "fx", "voice": "voice", "mix": "mix", "pauses": "cut", "assemble": "cut", "export": "exchange",
    "sync": "footage", "proxy": "footage", "split": "footage", "chapters": "footage", "captions": "captions",
    "safe": "check", "check": "check", "deliver": "deliver", "licences": "licences", "licenses": "licences",
}


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    if argv[0] in ("-V", "--version"):
        print(VERSION)
        return 0
    name = argv[0]
    if name not in COMMANDS:
        print(f"No command '{name}'. One of: {', '.join(sorted(set(COMMANDS)))}", file=sys.stderr)
        return 2
    module = importlib.import_module(f"studiolib.{COMMANDS[name]}")
    try:
        return module.main(name, argv[1:]) or 0
    except StudioError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped. Run the same command to carry on.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
