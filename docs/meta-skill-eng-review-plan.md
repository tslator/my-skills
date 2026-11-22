# Plan — meta-skill-eng-review

Status: approved 2026-11-21. Owner: meta-skills library.

## Background

`meta-skill-eng-brief` generates `docs/eng-brief.md` bridge documents from
PRDs. A recent brief violated the skill's own dictates (provenance tags,
read-back citations, capability/technology separation) and its built-in
step-9 self-verification missed the gaps. Assessment of reusing the generic
`/review` code-review skill vs. a specialized reviewer concluded:

- `/review` skills review code diffs; none of the brief's formal rules
  (RB-ID citations, ID permanence, section-4 presupposition checks,
  changelog reconciliation) are knowable to them.
- The brief's step 9 is self-review by the generating agent in the same
  context — structurally biased. The reviewer's value is adversarial
  re-derivation from the PRD in a fresh session.

**Decision:** create `meta-skill-eng-review`, borrowing `/review`'s pattern
(independent session, checklist-driven, severity-ranked findings) with
brief-specific content.

## Design decisions

- Two files, mirroring the brief skill's pattern: `SKILL.md` (workflow +
  rules) + `audit-checklist.md` (normative check catalog, may grow).
- The reviewer never edits the brief, PRD, or beads; findings report only.
- Normative spec = `meta-skill-eng-brief/SKILL.md` + `eng-brief-template.md`;
  checklist cites rules back into them; reconcile in the same commit when
  the dictates change.
- Fresh-session audit; re-derive from the PRD; trust nothing in the brief,
  including quoted evidence.
- Report: single append-only `docs/eng-brief-review.md`; header names the
  brief-version/last-run audited and spec revision; each audit appends a
  run section (findings table + verdict); rows are never rewritten.
- `meta-skill-eng-brief` step 9 automatically offers to run the review
  after emitting or updating a brief (text offer only; the review skill
  never self-triggers).
- Verdicts: `pass` (no blocking/major), `pass-with-minor`, `fail`.
- Severity: blocking | major | minor. Any blocking or major ⇒ not `pass`.

## New file: meta-skills/meta-skill-eng-review/SKILL.md

Frontmatter:

- name: meta-skill-eng-review
- description: Use when a generated or updated engineering brief must be
  audited before it drives planning, skill selection, or task tracking.
  Covers independent PRD re-derivation, provenance and read-back citation
  audits, requirement-ID permanence and changelog reconciliation,
  capability/technology separation checks, and derivation-coverage audits.
  Not for authoring or revising the brief (see meta-skill-eng-brief); not
  for skill enablement (see meta-skill-library-admin).
- Depends-on: meta-skill-eng-brief

Scope — In: brief + its PRD → findings report `docs/eng-brief-review.md`;
conformance, fidelity, derivability audits; verdict. Out: authoring/revising
the brief → meta-skill-eng-brief; skill enablement →
meta-skill-library-admin; bead creation → bd workflow.

Inputs:

- Brief: `docs/eng-brief.md` or `docs/briefs/<prd-name>.md`; PRD path from
  its header table. Missing PRD → stop; audit invalid without it.
- Normative spec: `meta-skill-eng-brief/SKILL.md` + `eng-brief-template.md`.
- Checklist: `audit-checklist.md` next to this file. Run every check.
- Previous version (delta audits): prior brief from git history or the
  header's `brief-version`; absent → first-run audit; skip ID-permanence
  diff checks and say so in the report.

Workflow:

1. Ingest: read PRD, brief, checklist; record brief-version and last-run in
   the report header; run in a fresh session — never audit a brief authored
   in the same context.
2. Conformance pass (A): mechanical checks against template and rules.
3. Fidelity pass (B): re-extract requirements from the PRD before rereading
   the brief's section 2; then diff; flag silent ambiguity resolutions,
   presupposed decisions, unmapped PRD bullets.
4. Derivability pass (C): task/ID coverage and the fresh-session test.
5. Emit report: append a run section to `docs/eng-brief-review.md` — one row
   per finding (check ID, severity, evidence quote, rule cited, suggested
   fix) plus verdict. Never edit the brief.
6. Re-audit: after fixes, re-run only failed checks plus checks whose fix
   touched their inputs; append; never rewrite rows.

Rules:

- Never edit the brief, the PRD, or beads; the report is the only output.
- Trust nothing in the brief: verify every quote against the PRD or the
  read-back log itself.
- Every finding cites a checklist ID and the brief-skill rule it enforces.
- A `confirmed` tag whose RB-ID row is missing, or whose quote doesn't match
  the log, is always blocking.
- Delta audits always diff against the previous version; ID renumbering,
  reuse, or deletion is always blocking.
- Report only what the checks cover; general prose critique is out of scope.

Done when:

- Every checklist ID has a result: pass, fail, or N/A with a reason.
- The verdict is stated and consistent with findings.
- The report names the brief-version and last-run audited and the spec
  revision used.

## New file: meta-skills/meta-skill-eng-review/audit-checklist.md

Pass A — Conformance (brief vs. template/rules):

- A1 every template section 1–9 present; header fields filled (blocking)
- A2 no template instructional comments left in the delivered brief (minor)
- A3 every requirement/constraint has ID, provenance tag, evidence; IDs
  well-formed and unique (blocking)
- A4 provenance tags ∈ {explicit, confirmed, assumed, open}; `agent-default`
  never in sections 2–3 (blocking)
- A5 every `explicit` evidence is a verbatim PRD quote (major)
- A6 every `confirmed` cites an RB-ID that exists in section 9, quotes the
  customer's answer, and the RB row lists the ID in "IDs affected" (blocking)
- A7 no `assumed` survives in a delivered brief — promoted or parked `open`
  (blocking)
- A8 section-4 statuses ∈ {open, confirmed, agent-default}; each `confirmed`
  carries an RB-ID (blocking)
- A9 ID permanence vs. previous version: no renumber/reuse/delete; removed
  keeps ID with status `removed` (blocking)
- A10 changelog matches the actual unchanged/new/changed/removed diff of
  this run (major)
- A11 read-back log append-only: prior RB rows byte-stable, RB-IDs not
  reused (major)

Pass B — Fidelity (independent re-derivation):

- B1 every PRD bullet maps to ≥1 requirement or cited supporting evidence
  (major)
- B2 no silent ambiguity resolution — every ambiguous PRD item is `open`
  with its question or has a read-back (blocking)
- B3 no capability term presupposes an unresolved section-4 decision (major)
- B4 no unnamed product presented as a requirement; undecided products are
  `open (A / B)` (blocking)
- B5 problem statement is the customer's words, jargon-free (minor)
- B6 analogous requirements tagged alike (minor)
- B7 section 8 lists every capability term used, glossed, drawn from
  taxonomy `Covers` clauses (minor)

Pass C — Derivability:

- C1 every requirement ID appears in ≥1 derivation task or is marked no-task
  with a reason (major)
- C2 derivation tasks reference only existing IDs (blocking)
- C3 resolved discussion items the release gate must reflect generate an
  "update PRD" task (major)
- C4 fresh-session test: a reader can derive plans/skill selections without
  re-asking any answered or deferred question (major)

## Edits to existing files

- `meta-skills/taxonomy.csv` — new row:
  `Project intake,Engineering brief review,meta-skill-eng-review,ready,meta-skill-eng-brief,"<description>"`
  (Depends-on qualifies: the audit is misleading without the brief skill as
  its normative spec.)
- `meta-skills/meta-skill-eng-brief/SKILL.md` — description gains
  `not for auditing the brief (see meta-skill-eng-review)`; Scope Out gains
  `brief audit → meta-skill-eng-review`; step 9 gains the automatic offer to
  run `meta-skill-eng-review` after emitting or updating the brief (text
  offer only).

## Enablement & validation

1. Enable both meta-skills via `meta-skill-library-admin` (it owns config
   writes; global config currently lists only `meta-skill-library-admin`).
2. Regression test: run the reviewer against the brief that exhibited the
   violations; it must flag the known violations, produce a verdict, and
   edit nothing.
3. Delta-mode check: audit a brief with ≥2 runs (changelog reconciliation,
   ID permanence).

## Work items

1. Create `meta-skills/meta-skill-eng-review/SKILL.md`.
2. Create `meta-skills/meta-skill-eng-review/audit-checklist.md`.
3. Add `meta-skills/taxonomy.csv` row.
4. Edit `meta-skills/meta-skill-eng-brief/SKILL.md` (routing + auto-offer).
5. Enable via `meta-skill-library-admin`.
6. Validate: regression run + delta-mode check.
