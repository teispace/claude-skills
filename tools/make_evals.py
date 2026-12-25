#!/usr/bin/env python3
"""Writes the trigger cases in plugins/video-studio/evals from the table below.

  python3 tools/make_evals.py

Each skill has requests in which it should be used, and near misses in which it should not. Cases
with a task to do are written by hand and live beside these; this file only touches folders whose
name starts with `uses-` or `skips-`.
"""

import shutil
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1] / "plugins/video-studio/evals"

USES = {
    "video-studio": ["We're launching a budgeting app in March and I need a launch film for it. I have no idea where to start. Plan it with me first, please.",
                     "I've got about 60 gb of clips from three shoots in one folder and we want to make 8 videos out of it over the next months. how should I set this up?"],
    "video-study": ["samples/rival-ad.mp4 is an ad I love. Can you go through it closely and tell me exactly how they do the transitions and why it feels so fast?",
                    "how did they make the logo pop in like that at the end of samples/ref.mov? i want to know how many frames etc"],
    "video-story": ["Write me a storyboard for a 30 second film about our refillable soap bottles. No footage yet.",
                    "my promo feels like a powerpoint, one slide after another. can you come up with a better idea and script? the current script is in brief.md"],
    "video-motion": ["Make an 8 second animated bar chart video of our quarterly sales: 12, 18, 25, 41. Dark background, 1080p.",
                     "Animate the logo in brand/logo.svg for the end of our videos, about 3 seconds"],
    "video-3d": ["I want a slow turntable shot of a perfume bottle, real looking glass, soft studio light, as an mp4",
                 "the blender scene in scenes/watch.py looks like plastic and takes 40 seconds a frame. help"],
    "video-footage": ["Can I use a 10 second clip from a Netflix show in the ad for my gym?",
                      "record the signup flow of our web app at localhost:3000 so we can use it in the demo video"],
    "video-edit": ["raw/interview.mp4 is 48 minutes of me talking. Cut it down to the best 5 minutes, take out the ums and long pauses.",
                   "pull 5 shorts out of podcast-ep12.mp4"],
    "video-sound": ["I need a warm female voiceover in English for this script, script.txt, to go over promo.mp4",
                    "the music in out/final.mp4 is drowning the speaker. music and voice are separate wav files in audio/"],
    "video-captions": ["put word by word captions on reel.mp4 like the big creators do",
                       "Make English and Hindi subtitles for lecture.mp4 as srt files"],
    "video-deliver": ["master.mov is done. I need versions for YouTube, Instagram Reels and LinkedIn",
                      "tiktok says my video.mp4 has an unsupported format. fix it"],
}
SKIPS = {
    "video-studio": "Which three video conferencing tools would you suggest for a team of ten?",
    "video-study": "Read sample.csv and tell me which columns have missing values.",
    "video-story": "Write three user stories for our login page.",
    "video-motion": "Add a fade when the menu opens on our React site.",
    "video-3d": "Our three.js product configurator on the website throws 'WebGL context lost' when I change routes. Find out why.",
    "video-footage": "Remove the background-color rule from styles.css.",
    "video-edit": "Cut this blog post in post.md down to 600 words.",
    "video-sound": "Add a unit test for the volume slider in Player.tsx.",
    "video-captions": "Write alt text and a caption for the photo in hero.jpg for our blog.",
    "video-deliver": "Compress the images in public/ so our landing page loads faster.",
}


def write(name, prompt, skill, fires):
    case = EVALS / name
    (case / "graders").mkdir(parents=True)
    (case / "prompt.md").write_text(f"---\nmax_turns: 4\ntimeout_seconds: 180\nallowed_tools: [Read, Glob, Grep, Skill]\ntags: [trigger, {skill}]\n---\n\n{prompt}\n",
                                    encoding="utf-8", newline="\n")
    limits = "min: 1" if fires else "min: 0\nmax: 0\narm: both"
    (case / "graders/skill.md").write_text(f"---\ntype: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?{skill}\"'\n{limits}\n---\n",
                                           encoding="utf-8", newline="\n")


def main():
    for old in [*EVALS.glob("uses-*"), *EVALS.glob("skips-*")]:
        shutil.rmtree(old)
    for skill, prompts in USES.items():
        for n, prompt in enumerate(prompts, 1):
            write(f"uses-{skill}-{n}", prompt, skill, True)
    for skill, prompt in SKIPS.items():
        write(f"skips-{skill}", prompt, skill, False)
    print(f"{sum(map(len, USES.values())) + len(SKIPS)} cases in {EVALS.name}/")


if __name__ == "__main__":
    main()
