# Security

## Reporting

Please report privately through [a security advisory](https://github.com/teispace/claude-skills/security/advisories/new). If you cannot, write to info@teispace.com. Do not open a public issue.

We confirm within 3 working days and tell you what we think within 10. We aim to fix a confirmed fault within 90 days, sooner when it is serious, and name you in the release if you wish.

Only the newest release gets fixes.

## What matters here

Skills are instructions that Claude follows with your permissions, and scripts that run on your computer. Of interest are above all:

- text in a skill that could lead Claude to harm the user or their data
- a script that runs something from a file name, a cut list, a transcript or a project file. Two files run code on purpose: a `scene.py` in Blender, and a `command` scene in `beats.json`. Treat a video project from someone else like any other program.
- the local file server used for drawing HTML scenes: it listens on 127.0.0.1 only and serves only the project folder
- a key that is printed, saved or sent to the wrong place
- a way to spend money without `--spend`
- a way to make `social.py` send something that nobody approved, send it twice, or send a key to another address than the network's own
- a comment, page or table that makes a skill follow orders written in it

## For users

Read a skill before you install it, from us or from anyone. Keep keys in environment variables. Open HTML scenes, `.blend` files and projects only from people you trust.
