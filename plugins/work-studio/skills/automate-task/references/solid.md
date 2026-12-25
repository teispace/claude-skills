# What makes a script last

## Twice is the same as once

- Name results after their input and date. If the result is there, skip it.
- Keep a list of what is done, and write to it **after** each item. For things that cannot be undone, write "trying" before and "done" after; an item left at "trying" is looked at by a person.
- Send the service's idempotency key if it has one.
- One run at a time: a lock file, `flock`, or `concurrency` in GitHub Actions.

## Files

- Write to a new name in the same folder and rename at the end, so nobody reads half a file.
- Move to a dated folder in place of deleting. Empty that folder by hand.
- Expect spaces, accents, two files with the same name in different case, and a full disk.
- In shell: `set -euo pipefail`, quotes around every variable, `--` before file names. Never `rm -rf "$DIR/"` when `$DIR` could be empty: use `"${DIR:?}"`.

## Networks

- A time limit on each request.
- Try again only for lost lines, 429 and 5xx, with growing waits, at most a few times. Honour `Retry-After`. Do not repeat a request that sends or pays unless the service can recognise it.
- Read all pages of a list.
- Check the form of the answer before you use it.
- Webhooks: check the signature on the raw body, answer at once, work afterwards, expect the same event twice and in the wrong order.

## Time

- Store times in UTC, show them in the person's zone.
- A daily job at 02:30 runs twice or not at all when the clocks change. Choose another hour.
- cron does not catch up on runs that a sleeping computer missed. launchd runs once after waking. GitHub may start late, and stops schedules in public repositories after 60 days without activity.

## Failing well

- End with a code other than 0. Tell a person, by a way they read, with what failed and what to do.
- Silence is also a failure: let someone be told when a run did **not** happen. A heartbeat service or a dated line in a shared file will do.
- Log what was done with ids and counts, no personal data and no keys. Let old logs go.

## With a model in the loop

- Ask for a fixed form, check it with code, and set aside what does not fit.
- Give it no more tools than the step needs. Whoever can write to its input can try to steer it.
- Cap runs and cost for each day.
- Keep twenty real examples with the right answer, and run them after every change.
