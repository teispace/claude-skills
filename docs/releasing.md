# Releasing

For maintainers.

1. In a pull request: raise `version` in `plugins/NAME/.claude-plugin/plugin.json` and `VERSION` in the script's own package: `studiolib/__init__.py` for video-studio, `sociallib/__init__.py` for social-studio. Each plugin has its own number and its own tag. Move the lines in `CHANGELOG.md` from "Unreleased" to the new version with its date.
2. Title: `chore(release): video-studio 0.2.0`. Merge when the checks are green.
3. Tag the merged commit and publish:

```bash
git switch main && git pull
claude plugin tag plugins/video-studio --dry-run
claude plugin tag plugins/video-studio --push
gh release create video-studio--v0.2.0 --title "video-studio 0.2.0" --notes-file notes.md
```

4. Install it from the marketplace on a clean computer and ask for one small job.

Users get a new version only when `version` changes. Merging to `main` without raising it does not reach those who have it installed.

## Every three months

- Read the sources in `docs/research.md` and in `presets.json` again, and correct dates and facts.
- Go through issues with "outdated fact".
- Run the evals, and write the result into the release notes.
