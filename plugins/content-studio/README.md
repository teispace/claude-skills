# content-studio

Four skills.

| Skill | What it does |
| --- | --- |
| [plain-writing](skills/plain-writing/SKILL.md) | Makes text clear and human, in the writer's voice |
| [web-copy](skills/web-copy/SKILL.md) | Headlines, landing pages, product texts, emails |
| [seo-check](skills/seo-check/SKILL.md) | What keeps a page out of search, with a page audit script |
| [source-research](skills/source-research/SKILL.md) | Answers in which each claim has a source |

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install content-studio@teispace
```

Then ask in your own words: "this sounds like a robot, fix it", "write the landing page for our app", "why is this page not in Google?", "is it true that ...?"

The page audit script needs Python 3.9. It fetches only the pages you name and each site's `robots.txt`.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
