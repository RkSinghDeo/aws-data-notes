# aws-data-notes

[![CI](https://github.com/RkSinghDeo/aws-data-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/RkSinghDeo/aws-data-notes/actions/workflows/ci.yml)

Short notes on AWS data engineering problems I ran into while building the projects on [my portfolio](https://rksinghdeo.github.io). One problem per note, with the fix, a snippet and the docs page I checked it against. Every python snippet runs in CI; anything that only runs on AWS says so.

## Notes

<!-- index:start -->
### redshift

- [A rolling 7 row window is not a 7 day window](redshift/rolling-7-rows-is-not-7-days.md) (2026-12-27)

### lambda

- [list_objects_v2 stops at 1,000 keys and does not raise](lambda/list-objects-v2-stops-at-1000-keys.md) (2026-12-28)

### bedrock

- [\bpii\b does not match pii_customers](bedrock/word-boundary-misses-pii-tables.md) (2026-12-27)
<!-- index:end -->

## How this repo works

- One markdown file per note, in a folder per topic. Each starts with a `date:` line and a `# title`.
- `python scripts/build_index.py` rewrites the list above. CI runs it with `--check` and fails if it is stale.
- `python scripts/run_snippets.py` runs every python block in the notes.
