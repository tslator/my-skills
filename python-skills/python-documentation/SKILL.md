---
name: python-documentation
description: Use when writing maintainable usage, API, and developer documentation. Covers README, docstring conventions, Sphinx/MkDocs sites, architecture decision records, onboarding docs. Not for machine-readable API contracts (see python-api-development), log message design (see python-logging-and-observability).
---

# Documentation

## Scope
In: README, docstring conventions, docs-site tooling and layout, API reference generation, architecture decision records (ADRs), onboarding docs, docs-as-code workflow.
Out (see other skills): machine-readable API contracts (OpenAPI etc.) → python-api-development; log message content and observability design → python-logging-and-observability; docstring linter configuration → python-code-quality.

## Workflow
1. **Identify the audience and doc type** for every page — the four types don't mix: tutorial (learning-oriented walk-through), how-to (task recipe for a working system), reference (neutral description: API, config), explanation (why it works this way). A page that tries to be two types is the most common docs failure.
2. **Pick the docs site tool** per the table below. Default MkDocs + mkdocstrings; switch only on the stated triggers.
3. **Generate API reference from docstrings**, never by hand-copying signatures. Docstrings live in code; the reference page imports them.
4. **Add ADRs** for decisions a future maintainer would ask "why?" about — one short file per decision, numbered, never edited after acceptance (supersede instead).
5. **Write the onboarding doc** so a new contributor makes their first merged PR without asking where things live.
6. **Verify**: the docs build passes in CI with warnings-as-errors, and a link checker reports no broken internal or external links.

## Docs site layout (MkDocs vs Sphinx)
| Situation | Tool |
|---|---|
| Default for new projects | MkDocs (Material) + mkdocstrings — Markdown, low config |
| C/C++ domain, or complex cross-referencing (intersphinx, math-heavy) | Sphinx + autodoc |
| Project already uses one | keep it; migrate only if explicitly asked |

Docs-as-code rules: docs live in-repo (`docs/`), are written in Markdown, change through the same PR review as code, and build in CI (`mkdocs build --strict` or `sphinx-build -W`).
Keep site navigation explicit (`nav:` in `mkdocs.yml`, `toctree` in Sphinx) so page order is reviewed like code, not left to alphabetical accidents.

## Docstring conventions
- **One style repo-wide**: Google or Numpydoc; pick one, enforce it with the docstring linter configured in python-code-quality.
- Docstrings carry the mechanical contract: one-line summary of behavior, args/returns/raises, and gotchas at the call site (thread safety, units, side effects).
- Prose pages carry narrative: setup, architecture, worked examples, design rationale. Never duplicate a tutorial inside a docstring or a signature inside a prose page.
- Public API gets a docstring; private helpers and tests don't need one.

## README
Required sections, in order:
1. One-paragraph what-and-why plus supported Python versions.
2. Install — a copy-pasteable quickstart that works on a clean machine (`uv add mypkg` or `pip install mypkg`), followed by a minimal working example.
3. Links to the docs site, issue tracker, and contributing guide.
4. One command that runs the test/lint gate (match python-code-quality).
Every command in the README is executed in CI or tests; a stale quickstart is a bug.

## Decision records and onboarding
- ADR format, one file per decision in `docs/adr/NNNN-title.md`: number, title, status (proposed/accepted/superseded-by-NNNN), context, decision, consequences. Accepted ADRs are immutable; new information gets a superseding ADR.
- Feature design docs get two standing sections that are filled even when the answer is uncomfortable: **Limitations** (what this design cannot do or will break under, as the starting point for the next change) and **Extensions** (candidate future work, including speculative "moonshot" ideas). Both are cheap to write now and expensive to reconstruct later.
- Onboarding doc contents: repo layout map, environment setup (the exact commands), how to run tests/lint/docs locally, code review and branch expectations, and a "first good issue" pointer.

## Failure modes
- **Quickstart drift:** the README install command no longer works after a dependency change. CI must execute it.
- **Redundant docstring types:** a docstring repeats type annotations that the signature already states. Keep the docstring to behavior, units, and gotchas.
- **Mixed doc types:** a page starts as how-to and grows an architecture essay and an API table. Split it by type.
- **Edited ADR:** an accepted ADR is rewritten when the decision changes, erasing the history of why it was made. Write a superseding ADR instead.

## Decision rule: write an ADR
Write one when a decision is costly to reverse, crosses packages or teams, or will prompt a future "why did we do this?". Routine choices that a linter already enforces do not need one.

## Rules
- Never merge a feature PR without updating the docs it affects; "docs later" is never scheduled.
- Never hand-maintain a second copy of the API reference — generate it from docstrings.
- Never mix doc types on one page; split tutorial/how-to/reference/explanation into separate pages.
- Never edit an accepted ADR; write a superseding one.
- Prefer one docstring style and one docs tool per repo; record the choice in CONTRIBUTING.
- Every docs build runs in CI with strict mode and a link check; warnings are failures.

## Done when
- `mkdocs build --strict` (or `sphinx-build -W`) and the link checker pass in CI.
- README quickstart is copy-pasteable and its commands are verified; required sections present in order.
- One docstring style is enforced repo-wide by the linter and public API is covered.
- API reference page is generated, not hand-written; at least the founding ADRs exist and the onboarding doc's setup commands run on a clean checkout.
