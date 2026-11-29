---
name: meta-skill-eng-review
description: Use when a generated or updated engineering brief must be audited before it drives planning, skill selection, or task tracking. Covers independent PRD re-derivation, provenance/RB-ID audits, symmetric requirement and constraint ID lifecycle checks, append-only reports, capability/technology separation, and derivation coverage. Not for authoring or revising the brief (see meta-skill-eng-brief); not for skill enablement (see meta-skill-library-admin).
Depends-on: meta-skill-eng-brief
---

# Engineering Brief Review

## Scope
In: brief + its PRD → findings report `docs/eng-brief-review.md`;
conformance, fidelity, and derivability audits; verdict.
Out (see other skills): authoring/revising the brief → meta-skill-eng-brief;
skill enablement → meta-skill-library-admin; bead creation → bd workflow.

## Inputs
- **Brief**: `docs/eng-brief.md` or `docs/briefs/<prd-name>.md`; PRD path
  from its header table. Missing PRD → stop; the audit is invalid without it.
- **Normative spec**: `meta-skill-eng-brief/SKILL.md` +
  `eng-brief-template.md`. Record its revision in the report header.
- **Checklist**: `audit-checklist.md` next to this file. Run every check.
- **Previous version** (delta audits): prior brief from git history or the
  header's `brief-version`; absent → first-run audit; skip ID-permanence
  diff checks (A9, A10) and say so in the report.

## Workflow
1. **Ingest**: read the PRD, the brief, and the checklist. Record the
   brief's `brief-version` and `last-run` and the spec revision in the
   report header. Run in a fresh session — never audit a brief you just
   authored in the same context.
2. **Conformance pass (A)**: mechanical checks of the brief against the
   template and the brief skill's rules — sections, tags, RB-ID citations,
   R-ID/C-ID permanence, section-4 RB-ID placement, and changelog-vs-diff.
3. **Fidelity pass (B)**: re-extract requirements from the PRD *before*
   rereading the brief's section 2; then diff the two extractions. Flag
   silent ambiguity resolutions, presupposed decisions, unmapped PRD bullets.
4. **Derivability pass (C)**: task/ID coverage and the fresh-session test.
5. **Emit report**: append a run section to `docs/eng-brief-review.md`
   (create if missing) — one row per finding: check ID, severity
   (blocking | major | minor), evidence quote, rule cited, suggested fix.
   Every checklist ID gets a result: pass, fail, or N/A with a reason.
   Verdict: `pass` (no blocking/major), `pass-with-minor`, or `fail`.
   Never edit the brief or any prior run row.
6. **Re-audit**: after the author fixes, re-run only the failed checks plus
   any check whose fix touched their inputs; append a new run section;
   never rewrite prior rows or replace the report. Prior audit runs remain
   byte-stable; correcting an old statement means adding a new run finding.

## Rules
- Never edit the brief, the PRD, or beads; the report is the only output.
- Trust nothing in the brief: verify every quote against the PRD or the
  read-back log itself.
- Every finding cites a checklist ID and the brief-skill rule it enforces.
- A `confirmed` tag whose RB-ID row is missing, or whose quote doesn't match
  the log, is always blocking.
- Delta audits always diff against the previous version; R-ID or C-ID renumbering,
  reuse, or deletion is always blocking.
- Report only what the checks cover; general prose critique is out of scope.

## Done when
- Every checklist ID has a result: pass, fail, or N/A with a reason.
- The verdict is stated and consistent with findings (any blocking or major
  finding ⇒ not `pass`).
- The report names the brief-version and last-run audited and the spec
  revision used.
