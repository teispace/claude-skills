# dev-studio

Six skills.

| Skill | What it does |
| --- | --- |
| [plan-change](skills/plan-change/SKILL.md) | A plan before the code |
| [test-first](skills/test-first/SKILL.md) | A failing test, then the code |
| [debug-cause](skills/debug-cause/SKILL.md) | The cause before the fix |
| [review-change](skills/review-change/SKILL.md) | Faults that matter in a diff |
| [secure-code](skills/secure-code/SKILL.md) | Holes in your own code, and how to close them |
| [ship-release](skills/ship-release/SKILL.md) | Commit, pull request, version, notes, rollout, way back |

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install dev-studio@teispace
```

Then ask in your own words: "how should we build this?", "do it test driven", "why does this fail only on the server?", "review my branch", "is our API safe?", "write the release notes"

The skills use the tools your project has. They install nothing and publish nothing without your word.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
