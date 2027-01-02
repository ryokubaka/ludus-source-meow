# Workflows

| Workflow | When | What |
|---|---|---|
| [`ci.yml`](./ci.yml) | PRs and pushes to `main` | Runs tests. On `main` (and not a `chore(release):` commit), tag and publish from `CHANGELOG.md`. |
| [`pr-summary.yml`](./pr-summary.yml) | PRs | Fill the title and `## Summary` from `CHANGELOG.md`. Later pushes refresh that text while `<!-- meow-pr-summary -->` is still in the description. |

## Checks

CI runs the repository checks on pull requests and on pushes to `main`. A failed check blocks the release job. The checks include `scripts/check-exercise-manifests.py`, which compares each exercise manifest with its range config and roles.

## Release job

Same shape as [ctf-arena](https://github.com/ryokubaka/ctf-arena): notes live under `[Unreleased]`. After checks pass on `main`, `node scripts/release.mjs ci`:

- tags the newest `## [X.Y.Z]` heading if that tag is missing, then
- promotes Unreleased to the next patch (or minor/major when Unreleased includes `<!-- release: minor -->` / `<!-- release: major -->`) in the **same job**, then tags and creates the GitHub Release.

`chore(release):` commits skip the workflow so the bot push does not loop.

GitHub Release titles stay `vX.Y.Z`. After merge, this source still promotes `[Unreleased]` and publishes from that heading.

## Pull request summary

When a pull request opens, [`.github/workflows/pr-summary.yml`](./pr-summary.yml) writes the title and `## Summary` from `CHANGELOG.md`:

- Title: `Unreleased - Feature, feature, and feature` (or `vX.Y.Z - …` when the notes already sit under a version heading)
- Body: one bullet per changelog item, with the `[Tag]` prefix removed

Delete `<!-- meow-pr-summary -->` to keep a hand-edited description.

Local:

```bash
node --test scripts/release.test.mjs scripts/changelog.test.mjs
node scripts/release.mjs plan
node scripts/changelog-pr.mjs
node scripts/check-changelog.mjs
```
