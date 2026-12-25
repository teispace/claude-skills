# How decisions are made

Teispace owns the repository. The maintainers are listed in [CODEOWNERS](.github/CODEOWNERS).

- **Small changes**: one maintainer approves.
- **New skills, new plugins, changes to a description or to `beats.json`**: an issue with a proposal first, open for at least a week, so that others can speak.
- **Disagreement**: evidence counts, such as a test, an eval or a film. If it stays open, a maintainer decides and writes down why.
- **Becoming a maintainer**: after several good contributions and reviews, by invitation.

## Releases

Versions follow [Semantic Versioning](https://semver.org) for each plugin. A change that breaks existing projects or commands raises the first number, or the second one before 1.0. How to release is in [docs/releasing.md](docs/releasing.md).
