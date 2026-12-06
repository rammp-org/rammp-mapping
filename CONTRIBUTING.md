# Contributing

This repo follows the RAMMP module workflow, as rammp-perception does.

## Pre-commit hooks

Style is enforced before each commit: Python with Ruff, Dockerfiles with hadolint, workflows with
actionlint, Markdown with mdformat, plus general file hygiene. Run this once after cloning:

```bash
uv tool install pre-commit
pre-commit install
```

## Branches

- `main`: demo-ready, deployable. Updated from `dev` by PR.
- `dev`: staging ground for tested code. PRs land here.
- `feature/<brief-description>` or `bug/<brief-description>`: your working branch, from the latest `dev`.

## Workflow

1. `git switch dev && git pull`, then `git switch -c feature/<brief-description>`.
1. Develop and test. `make test` and `make check` must pass, and the image must build (`make nvblox`,
   natively on a Jetson).
1. Open a PR into `dev`. CI runs the tests, validates the fragments and builds the image. A push to `dev`
   or `main`, or a `v*` tag, publishes it to `ghcr.io/rammp-org/rammp-mapping/<image>`.

## Fragments

Each image ships a `rammp-alternative.<name>.yaml`: the sheppy alternative that runs it, which
rammp-deployments transcribes into its manifest. Keep it in step with the image: its command, params, and
the topics it publishes and subscribes to.
