---
name: ship-release
description: Takes finished work to its users - final checks, commits, pull request, version, changelog, release notes, staged rollout and way back. Use when someone wants to commit, open a pull request, merge, tag a version, write a changelog or release notes, publish a package or deploy. Not for writing the code or for reviewing somebody else's change.
---

# Ship it

Two questions decide whether something is ready. Did I see it work? How do we get back?

## 1. Prove it

Run the project's own checks now, on this state: tests, types, lint, build. Then use the thing once as a user would. Read the output; an ended command is not a passed one. "It should work" is not a result. If something was not run, write that down.

## 2. Look at what goes out

`git status` and the full diff. Take out trial prints, commented code, files that slipped in, keys. A large or generated file: on purpose? Unrelated changes go into a commit of their own.

## 3. Commit

Follow the project's style: read the last twenty commits. If there is none: a short line that says what changes for the reader, then why, if the diff does not show it. One thought for each commit, and each one runs. Never go around a hook that fails; repair what it found. Do not rewrite history that others have.

## 4. Pull request

Look for a template. Else four parts: what and why; how it was tested, with real results; what to look at closely; how to undo it. Pictures for things one sees. Small ones are read sooner and better.

## 5. Version and notes

By [Semantic Versioning](https://semver.org/): breaks something for users: first number. New: second. Repaired: third. The code decides, not the wish for a small number.

Release notes are for people who use it. Lead with what they can do now, or must do. "Exports no longer fail for files over 2 GB" over "refactor stream handler". What breaks stands on top, with the steps to change over. Leave out inner work. Name people who helped, if the project does so.

If the project has a release tool, use it. Do not tag by hand beside it.

## 6. Out, in steps

The list for going live, with data changes, stages and the way back, is in [references/live.md](references/live.md). In short: way back written down and tried, first a small part, watch, then the rest.

**Push, merge, publish, tag and deploy only if the person asked for that very step.** A finished change is not an order to release it. Before a package is published, show the list of files in it: `npm pack --dry-run`. A published version can hardly be taken back.

## 7. After

Look at it live. Errors, speed and the one number that should change, right away and again the next day. Then say: what is out, since when, how it is doing, what is left open. Remove old flags and branches when it has settled.
