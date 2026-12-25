---
name: review-change
description: Reviews a diff, branch or pull request for real faults - wrong behaviour, missed cases, security, data loss, weak tests - and handles review comments received. Use when someone asks for a code review, a second look before merging, whether a change is safe, or how to answer reviewers. Not for auditing a whole codebase or for fixing a known bug.
---

# Review a change

The point is to find what would hurt. A review with thirty remarks about names hides the one about lost data.

## Before reading the code

1. What should this change do? Read the description, the issue, the plan. If nobody says, ask, or derive it and say so.
2. Get the whole difference against the branch it goes into, and its size. Over about 400 lines, suggest splitting it, and review by parts.
3. Do the tests and checks pass? Run them if you can. Look at CI, not at the sentence "tests pass".

## Read

First the tests: what do they promise? Then the change, then **the code around it that did not change**: callers, the other place that does the same, the old data. Many faults are in what the diff does not show.

Ask in this order:

1. **Does it do what was asked**, all of it, and nothing besides?
2. **When does it break?** Empty, zero, very many, twice at the same time, half way, slow network, wrong order, other time zone, other language, old client with new server.
3. **Can someone misuse it?** Input that reaches a query, a command, a path or a page. A check on who may do this, on the server, for this very record.
4. **Can data be lost or wrong?** Moves of data on large tables, missing transaction, no way back.
5. **Do the tests catch it?** Would they fail if the main line were taken out?
6. **Will the next person understand it?** Only what truly gets in the way.

## Prove it

For each fault, follow the path with a concrete input until the wrong result. Can it get there at all, or does an earlier check stop it? Write a small test if in doubt. What you cannot show is a question, and is written as one. Do not report what the project does on purpose, what a formatter handles, or faults that were there before, unless they are grave; then list them apart.

## Report

Start with the verdict: ready, ready after small things, or not ready, and why, in one sentence. Then the faults, worst first:

> **`orders/refund.ts:48`: a refund can be paid twice.** Two requests at once both read `status = open` before either writes. Lock the row, or make the update conditional on the status.

Place, what happens and when, way out. Three levels: **must** (before merging), **should**, **may**. No praise as padding. Finding nothing is a result: say what you checked.

Do not change the code unless asked to.

## When you receive a review

Read all of it first. Check each point against the code: reviewers are sometimes wrong, and you know things they do not. Right: fix it, one point at a time, with a test. Wrong: say why, with the line or test that shows it. Unclear: ask before you build the wrong thing. Do not agree to be polite, and do not call a point done that you have not checked. Posting answers in the person's name needs their yes.
