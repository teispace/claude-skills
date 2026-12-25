# Evals

Cases for `claude plugin eval`. Each folder has a `prompt.md` and one or more graders.

| Folders | Ask |
| --- | --- |
| `uses-*` | Is the right skill opened for a request in everyday words? |
| `skips-*` | Does it stay out of a request that only sounds like it? |
| `works-*` | Is the work done the way the skill says? |

`uses-*` and `skips-*` come from `triggers.json`; edit that and run `python3 tools/make_evals.py`. `works-*` are written by hand.

```bash
claude plugin eval plugins/content-studio --scaffold --allow-tools Bash Write
```

A run starts many Claude sessions and uses your own plan or credit, so continuous integration does not do it. `--scaffold` runs the small `fixture.sh` scripts here; read them first. Put the result in your pull request when you change a description.
