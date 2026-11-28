---
name: arch-render-automation
description: Use when wiring diagram rendering and regression checks into CI. Covers failing on render errors and choosing structural or visual comparisons to detect unintended changes with free/open-source tooling. Not for local failure triage (see arch-render-diagnostics), environment pinning (see arch-reproducible-rendering).
---

# Automate Diagram Rendering and Regression Checks

## Scope
In: CI/CD wiring that renders every diagram source on change and detects
unintended output drift — the pipeline that keeps diagrams honest.
Out (see other skills): triaging a failure locally → `arch-render-diagnostics`;
the pinned environment the job runs in → `arch-reproducible-rendering`; the
per-file pass/fail gate definition → `arch-validate-syntax-rendering`.

## Workflow
1. **Render-on-change job.** A CI job (or pre-commit for small repos) runs
   the render script over the source set with the pinned environment (see
   `arch-reproducible-rendering`): parse check → render required formats →
   mechanical checks (exists, nonempty, content sanity). Any red file fails
   the job — reuse the gate from `arch-validate-syntax-rendering`, do not
   reinvent it here.
2. **Choose the regression comparison per diagram — the skill's core
   decision:**
   - *structural diff* (default for text sources): parse the produced SVG
     and compare element/text/edge sets, or diff the source itself — robust
     to pixel noise, catches meaning changes;
   - *visual diff* (high-stakes or editor formats): rasterize both revisions
     and pixel-diff with a tolerance (e.g., ImageMagick `compare -metric
     AE`, or pixelmatch via node); catches layout regressions structural
     diffs miss;
   - *source-only* for diagrams where layout churn is expected: fail on
     parse/render only, no output comparison.
   Record which tier each diagram is in; the tier is an acceptance decision
   (see `arch-acceptance-criteria`).
3. **Golden-baseline management.** Structural/visual tiers need a committed
   or cached baseline. Baselines update only through an explicit, reviewed
   step (a `--update-goldens` job artifact attached to the PR that changed
   the diagram) — never auto-update on failure, which launders real
   regressions into "new normal" (see `arch-render-diagnostics` integrity
   rule).
4. **Drift check for tracked renders.** When rendered images are committed
   (see `arch-diagram-source-control`), CI re-renders and fails if the
   committed artifact differs from fresh output — source and render must
   move together.
5. **Offline and license gates ride along**: the no-egress render test (see
   `arch-offline-rendering`) and the vendored-asset license scan (see
   `arch-asset-licensing`) run as steps in the same job so isolation and
   licensing cannot rot between releases.
6. **Report legibly**: per-file table in the job summary (file, parse,
   render, diff verdict), artifacts containing failed renders and diffs —
   the evidence `arch-render-diagnostics` needs should arrive pre-collected.
7. **Verify the pipeline fails**: inject a broken source, a stale tracked
   render, and a forbidden egress attempt on a test branch; all three must
   go red (see `arch-validate-syntax-rendering` step 7 — an untested gate
   is decoration).

## Pipeline sketch

```text
on: paths docs/diagrams/** vendor/**
  1. restore pinned render env (image tag from lockfile)
  2. parse gate (plantuml -checkonly, dot -Tcanon, d2 --check, mmdc)
  3. render set → dist/
  4. mechanical checks (size/content per file)
  5. tier check: structural diff | visual diff | source-only
  6. tracked-render drift check (if applicable)
  7. offline + license scan steps
  8. summary table + artifacts on failure
```

## Rules

- Never auto-update goldens on failure (step 3); baseline changes are
  reviewed edits.
- Never mark a diagram's tier implicitly; the tier is recorded per diagram
  (step 2).
- Never let the job pass on skipped files — count rendered vs expected
  (step 1, see `arch-validate-syntax-rendering`).
- Never use proprietary rendering SaaS as the CI renderer; free/open-source
  tooling only (see `arch-tooling-selection`, `arch-asset-licensing`).

## Done when

- Every source renders in CI with the pinned environment on change.
- Each diagram has a recorded comparison tier and passing checks.
- Tracked-render drift is detected automatically where applicable.
- The pipeline has been proven red on injected faults.
