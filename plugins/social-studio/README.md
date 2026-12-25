# social-studio

Five skills.

| Skill | What it does |
| --- | --- |
| [social-plan](skills/social-plan/SKILL.md) | Goals, networks, topics and a calendar one can keep up |
| [social-create](skills/social-create/SKILL.md) | Posts, threads, carousels and short scripts, each for its place |
| [social-publish](skills/social-publish/SKILL.md) | A queue of posts, checks, scheduling and sending through official APIs, after your yes |
| [social-reply](skills/social-reply/SKILL.md) | Sorts comments and drafts answers |
| [social-measure](skills/social-measure/SKILL.md) | Says which posts worked, how sure that is, and what to try next |

```bash
claude plugin marketplace add teispace/claude-skills
claude plugin install social-studio@teispace
```

Then ask in your own words: "plan our first month on Instagram", "turn this talk into a LinkedIn post", "what do I answer to this comment?", "which posts worked?"

Publishing works with Bluesky, Mastodon, X, LinkedIn, Threads, Instagram, Facebook pages, YouTube, TikTok, Telegram and Discord, through their official APIs. It needs Python 3.9 and your own access keys as environment variables. **Nothing is sent before you have said yes to the exact text**, and a changed word needs a new yes. There are no likes, follows or messages to strangers, and there will not be.

The network parts were tested against a pretend server, not against live accounts. Begin with something harmless.

Everything else is in the [repository's README](https://github.com/teispace/claude-skills#readme).
