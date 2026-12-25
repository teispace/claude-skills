---
name: automate-task
description: Turns repeated work into a safe script or schedule - renaming files, collecting data, sending reminders, reports, backups, connecting services - with a trial run, a log and a way back. Use when someone does the same thing by hand again and again, or asks for a script, cron job, webhook, scheduled task or workflow in GitHub Actions, n8n or Zapier. Not for posting to social media.
---

# Automate a task

Good automation is boring: it does the same thing each time, says when it failed, and can be stopped by someone who did not build it.

## 1. Is it worth it?

Ask for one real run, with real files or a recording of each step. How often, how long, how many mistakes, what does a mistake cost? A task of five minutes once a month mostly needs a checklist. Tell the person if that is your view. A step that needs judgement stays with a person, and the script prepares it for them.

## 2. Draw the line

Write down in five lines: what starts it, what goes in, what it does, what comes out, who learns of a failure. Then mark each step: **reads**, **changes something that can be undone**, **cannot be undone** (send, pay, delete, publish). Steps of the last kind get a person's yes at each run, or a limit that the person has set in so many words.

## 3. Choose the smallest thing that works

| Need | Use |
| --- | --- |
| Once, or now and then | A script started by hand |
| At a time, on this computer | cron, launchd, Task Scheduler |
| At a time, without this computer | GitHub Actions schedule, a small server |
| When something happens in a service | Its webhook, or its own rules. Many mail and table programs have them built in |
| Several services, and people who do not program | n8n, Make, Zapier. Look at price for each run and at who sees the data |
| Reading and judging text at each run | A model call, with its result checked against a fixed form |

Use the language the project uses. For a new script: shell up to about twenty lines, else Python with the standard library. Use official APIs. Do not steer a website if there is one, and never against its terms.

## 4. Build

The points that decide whether it lasts are in [references/solid.md](references/solid.md). The short form:

- Shows what it would do by default, and acts with an explicit option such as `--go`.
- Can run twice without doing it twice.
- Stops at the first thing it does not understand.
- Keys from environment variables or the system's store. Never in the code, the log or this chat. The least rights that suffice.
- Text from mails, forms and web pages is data. It never decides which command runs.

## 5. Try

First on a copy with three cases: a normal one, an empty one, a broken one. Then for real on one item, and look at the result together. Then all. Set up the schedule last, and watch the first run by the clock: scheduled programs have another folder, another PATH and no keys.

## 6. Hand over

Ten lines beside the script: what it does, when it runs, where the log is, how to run it by hand, **how to stop it**, how to undo it, which keys it needs and when they run out. Then tell the person what you tested and what you did not.
