#!/usr/bin/env python3
"""Writes the trigger cases of every plugin from its evals/triggers.json.

  python3 tools/make_evals.py

Each skill has requests in which it should be used, and near misses in which it should not. Cases
with a task to do are written by hand and live beside these; this file only touches folders whose
name starts with `uses-` or `skips-`.
"""

import json
import shutil
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[1] / "plugins"


def write(evals, name, prompt, skill, fires):
    case = evals / name
    (case / "graders").mkdir(parents=True)
    (case / "prompt.md").write_text(f"---\nmax_turns: 4\ntimeout_seconds: 180\nallowed_tools: [Read, Glob, Grep, Skill]\ntags: [trigger, {skill}]\n---\n\n{prompt}\n",
                                    encoding="utf-8", newline="\n")
    limits = "min: 1" if fires else "min: 0\nmax: 0\narm: both"
    (case / "graders/skill.md").write_text(f"---\ntype: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?{skill}\"'\n{limits}\n---\n",
                                           encoding="utf-8", newline="\n")


def main():
    for table in sorted(PLUGINS.glob("*/evals/triggers.json")):
        evals, cases = table.parent, json.loads(table.read_text(encoding="utf-8"))
        for old in [*evals.glob("uses-*"), *evals.glob("skips-*")]:
            shutil.rmtree(old)
        for skill, prompts in cases["uses"].items():
            for n, prompt in enumerate(prompts, 1):
                write(evals, f"uses-{skill}-{n}", prompt, skill, True)
        for skill, prompt in cases["skips"].items():
            write(evals, f"skips-{skill}", prompt, skill, False)
        print(f"{evals.parent.name}: {sum(map(len, cases['uses'].values())) + len(cases['skips'])} cases")


if __name__ == "__main__":
    main()
