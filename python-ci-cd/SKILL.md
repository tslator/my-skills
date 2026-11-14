---
name: python-ci-cd
description: Use when automating builds, tests, quality checks, and releases in pipelines. Covers GitHub Actions layout (default), caching, matrix testing, release automation, secret injection into pipelines. Not for configuring the quality tools themselves (see python-code-quality), runtime environment design (see python-deployment), publishing mechanics (see python-packaging-and-distribution).
---

# CI/CD

## Scope
In: pipeline layout and triggers, dependency caching, Python×OS matrix, release automation triggered by tags, secret injection into pipelines.
Out (see other skills): formatter/linter/hook configuration → python-code-quality; runtime environments, containers, process management → python-deployment; build backend and publish mechanics → python-packaging-and-distribution; secret rotation policy → python-application-security.

GitHub Actions is the default platform; equivalents exist (GitLab CI, Azure Pipelines) — port the same gate structure, not Actions-specific syntax.

## Workflow
1. **Identify the gates.** The pipeline runs exactly what local pre-commit hooks run (see python-code-quality): format check, lint, type check, tests. If a gate has no local equivalent, add it locally first — CI is not where a gate is born.
2. **Lay out workflows.** One workflow per purpose (`ci.yml` for PRs and main, `release.yml` for tags). PRs and pushes to main run the same job so main is never greener than the PR it came from.
3. **Add caching** keyed on the lock file (see Caching below) — every job installs dependencies, so uncached installs are pure waste.
4. **Add a matrix where it pays.** Matrix over Python versions the project supports and OSes users actually run on; skip the matrix for pure-tooling repos with one supported OS.
5. **Automate releases** from tags, not manual runs (see Release automation).
6. **Verify**: open a throwaway PR — CI runs the full gate set and fails on an introduced lint error; a tag push produces a release; no job has more permissions than it uses.

## Pipeline layout (GitHub Actions)
```yaml
# .github/workflows/ci.yml
name: CI
on:
  pull_request:
  push: { branches: [main] }
permissions: { contents: read }
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<full-commit-sha>   # pin to SHA, not tag
      - uses: astral-sh/setup-uv@<full-commit-sha>
      - run: uv sync --frozen
      - run: uv run pre-commit run --all-files
      - run: uv run pytest
```
- Triggers: `pull_request` for gates, `push: main` for the same gates plus coverage/artifacts, `push: tags: ["v*"]` for release.
- Pin every third-party action to a full commit SHA; dependabot/renovate bumps the SHA.
- Keep `permissions:` minimal at workflow level (`contents: read`) and grant more only per-job.
- One job per gate class (lint, type, test) so failures name the gate; shared setup goes in a composite action or reusable workflow, not copy-paste.

## Caching and matrix testing
- Cache dependencies keyed on the lock file: with uv/pip, use the setup action's built-in cache or `actions/cache` with `key: deps-${{ runner.os }}-${{ hashFiles('uv.lock') }}`. Never key on a mutable date; a stale cache is worse than none.
- Matrix shape: the supported Python versions (e.g. 3.11–3.13) × `ubuntu-latest`, adding `windows-latest`/`macos-latest` only when the package ships C extensions or is OS-sensitive.
- A matrix pays when it catches version-specific bugs; it does not pay for applications deployed to one pinned runtime — one job on the deployed version is enough there.
- Use `fail-fast: false` so one red cell doesn't hide the others.

## Release automation
- Tag-triggered workflow: `on: push: tags: ["v*"]` → build sdist+wheel, run smoke checks, create the GitHub release. Build-and-publish mechanics belong to python-packaging-and-distribution; this skill owns only the trigger, job wiring, and secret hand-off.
- Never release from a manually dispatched run of an arbitrary branch; the tag is the release contract.
- Gate the publish step on the full test matrix being green for that exact commit.

## Secrets in pipelines
- Inject secrets as job/step `env` from `secrets.*`; never write them to files or echo them. GitHub masks registered secrets in logs, but masking is a backstop, not a design.
- Prefer short-lived OIDC credentials (e.g., PyPI trusted publishing, cloud role assumption) over long-lived stored tokens; store a token only when OIDC is unavailable.
- Fork-PR safety: `pull_request` runs get no secrets and must not need them. If a gate truly needs a secret, require maintainer approval (`pull_request_target` with environment protection) and never check out fork code with elevated rights.
- Rotation policy and secret storage outside CI → python-application-security.

## Rules
- Never expose secrets to fork PRs or to jobs that check out untrusted code.
- Never reference a third-party action by mutable tag (`@main`, `@v4`); pin to a full commit SHA.
- Pipelines run the same gates as local pre-commit hooks (see python-code-quality); never weaker, never a divergent tool config.
- Never release from anything but a tag; never publish from a workflow that skipped the test gate.
- Prefer `permissions: contents: read` as the default and widen per job with a comment stating why.
- Never `pip install` unpinned tooling in CI; jobs install from the lock file (`uv sync --frozen` or equivalent).

## Done when
- A PR runs lint, type, and test gates and fails on an intentionally introduced violation.
- Pushes to main and PRs run the identical job set; main is green.
- Dependency caching hits on second runs (cache hit visible in logs).
- Every third-party action is SHA-pinned and workflow permissions are read-only by default.
- A `v*` tag produces a release without manual steps; publishing uses OIDC or a documented stored secret with no secret visible in logs.
