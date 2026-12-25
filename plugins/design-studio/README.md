# design-studio

Three skills.

| Skill | What it does |
| --- | --- |
| [interface-design](skills/interface-design/SKILL.md) | Pages and screens with a character of their own |
| [web-check](skills/web-check/SKILL.md) | Tests in a real browser: tasks, sizes, keyboard, speed |
| [diagram-draw](skills/diagram-draw/SKILL.md) | Clear diagrams in Mermaid, SVG or HTML |

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install design-studio@teispace
```

Then ask in your own words: "build a page for my pottery classes", "test the signup on a phone and with the keyboard", "draw how a request goes through this system"

Checks in a browser need browser tools in your session, or Playwright in your project. A small script for colour contrast needs Python 3.9.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
