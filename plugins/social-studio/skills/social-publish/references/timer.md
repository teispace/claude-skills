# Send on time

`social due --live` looks at every post, sends those that are approved and due, and ends. Something has to start it, about every ten minutes.

A post that a network refused, or that ended as `UNSURE`, is not tried again by the timer. It waits for a person, so read the log.

## Which way

| Way | Good for | Mind |
| --- | --- | --- |
| By hand | A few posts a week | Nothing to set up |
| The computer's own timer: cron, launchd, Task Scheduler | One person | The computer has to be awake. Keys have to be readable for the timer |
| GitHub Actions in a **private** repository | A team | Starts can be minutes late or left out at busy times; the state has to be written back |
| Buffer, Postiz and others | Many accounts | A fee, or a server |

YouTube, TikTok, LinkedIn, Instagram and Facebook also let you plan posts in their own apps.

## cron

```
*/10 * * * * cd /path/to/project && . "$HOME/.social-keys" && python3 /path/to/social.py due --live >> social/timer.log 2>&1
```

Two runs cannot send at the same time. If a run was killed, `social/.sending` stays behind; look whether the post went out, then delete the file.

## GitHub Actions

```yaml
on:
  schedule: [{ cron: "*/15 * * * *" }]
permissions:
  contents: write
concurrency: social
jobs:
  due:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: python3 tools/social/social.py due --live
        env:
          BLUESKY_HANDLE: ${{ secrets.BLUESKY_HANDLE }}
          BLUESKY_APP_PASSWORD: ${{ secrets.BLUESKY_APP_PASSWORD }}
      - if: always()
        run: |
          git config user.name "social timer"
          git config user.email "social@example.invalid"
          git add social/queue
          git diff --cached --quiet || { git commit -m "chore: record what was sent" && git push; }
```

Copy the `scripts` folder of this skill to `tools/social`. The last step matters: without it the next run does not know what went out, and posts it again. If the push fails, the run turns red: stop the timer at once and look. A schedule needs at least five minutes between runs.

## Stop it

Delete the cron line or disable the workflow. To hold one post, set `when` to `null`. In a crisis, stop the timer first and talk after.
