# work-studio

Two skills.

| Skill | What it does |
| --- | --- |
| [data-report](skills/data-report/SKILL.md) | From a table to a correct, short report |
| [automate-task](skills/automate-task/SKILL.md) | Repeated work as a safe script or schedule |

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install work-studio@teispace
```

Then ask in your own words: "what stands out in sales.csv?", "every Monday I rename three reports, can that run by itself?"

The table script needs Python 3.9, reads the file and changes nothing.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
