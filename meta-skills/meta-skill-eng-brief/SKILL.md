---
name: meta-skill-eng-brief
description: Use when a PRD or customer conversation must be turned into an engineering-level brief that plans, skill selection, and task tracking derive from. Covers read-backs, permanent requirement/constraint IDs and provenance, capability-versus-technology separation, decision logging, delta re-runs, and derivation-ready tasks. Not for skill enablement (see meta-skill-library-admin); not for auditing the brief (see meta-skill-eng-review).
---

# Engineering Brief Interview

## Scope
In: PRD or customer conversation → `docs/eng-brief.md` bridge document;
interview rounds with read-backs; requirement/constraint IDs and provenance tags;
delta re-runs; derivation-ready task list.
Out (see other skills): skill enablement → `meta-skill-library-admin`;
task tracking → the beads (`bd`) workflow; brief audit →
`meta-skill-eng-review`. Skill authoring is outside this library's runtime
scope: repository contributors follow `AGENTS.md` and
`SKILL_TEMPLATE.md` rather than treating a brief as a skill specification.

## Inputs and artifact
- **PRD**: a file path or pasted text. The brief defaults to
  `docs/eng-brief.md`; use `docs/briefs/<prd-name>.md` when the repo
  keeps multiple PRDs, and record the chosen path in the header table.
  Create `docs/` if missing.
- **Template**: `eng-brief-template.md` next to this file. Copy its
  structure verbatim into the brief and fill every placeholder.
- **Capability vocabulary**: derive terms from the `Covers` clauses in
  each `<subject>-skills/taxonomy.csv`; record the terms used in brief
  section 8. Never author a standalone vocabulary.

## Workflow
1. **Ingest**: read the PRD and, if present, the existing brief —
   search `docs/eng-brief.md`, then `docs/briefs/*.md`. A brief exists →
   delta mode (step 6); none → first-run mode.
2. **Extract**: one requirement per distinct need. Quote the PRD evidence
   verbatim. Tag each `explicit` (PRD states it), `assumed` (inferred),
   or `open` (ambiguous — attach the exact question). Never silently
   resolve an ambiguity into a requirement.
3. **Separate capability from product**: "relational storage" is a
   requirement; "Postgres" is a technology decision. A PRD that names no
   product leaves that decision `open` in section 4 — never choose one
   without the customer. A taxonomy-derived default is recorded as
   `agent-default`, never `confirmed`; promoting it takes a customer
   read-back. A capability term may not presuppose an unresolved
   section-4 decision (no "client-side state" while storage is open);
   use `—` when no neutral term applies, and tag analogous requirements
   alike.
4. **Interview**: ask only `open` items and `assumed` items needing
   sign-off, one batch per round, phrased for a non-technical customer.
   Open items include every section-4 decision still `open` after
   extraction: before emitting, each was asked or its deferral recorded
   in the read-back log (Outcome `deferred`).
5. **Read-back gate**: after each round, restate the outcomes as "What I
   hear you saying is …" bullets and append each read-back, the
   customer's answer, and its outcome to the brief's read-back log
   (section 9). Only items the customer agreed to may be tagged
   `confirmed`. Do not write the brief until every item is
   `explicit`/`confirmed` or parked as `open`.
6. **Delta re-run**: re-read PRD + brief; classify every requirement and constraint
   unchanged / new / changed / removed; re-interview only changed, new,
   or newly-open items; append a changelog entry. Removed requirements and
   constraints keep their IDs with status `removed`.
7. **Emit brief**: assign stable `R-001` requirement and `C-001` constraint IDs
   in order of first appearance within each namespace; never renumber, reuse, or
   delete an ID. A confirmed section-4 decision cites its one RB-ID in the
   dedicated **RB-ID** column in section 4; do not duplicate that citation in
   Rationale or the decision log. Strip the
   template's instructional comments from the delivered brief.
8. **Derivation-ready list**: propose work items keyed to existing requirement
   and constraint IDs. Each C-ID that is not a standalone task is referenced as
   a task note or cross-cutting constraint. When an uncovered need was flagged, offer to file it as taxonomy
   feedback against `<subject>-skills/taxonomy.csv` (see
   meta-skill-library-admin) — an offer in text only; never write it or
   create beads yourself.
9. **Verify**: (a) every PRD bullet maps to ≥1 requirement or constraint — as its own
   ID or as cited supporting evidence; (b) every R-ID/C-ID appears in ≥1
   derivation-ready task/constraint note or is marked as needing no task;
   (c) a resolved discussion item whose
   outcome the release gate must reflect generates an "update PRD" task;
   (d) no capability term implies an open section-4 decision; (e) every
   requirement and constraint has an ID, provenance tag, and evidence; the changelog
   matches this run's diff; every template section is present. After
   emitting or updating the brief, always offer to run
   `meta-skill-eng-review` on it — an offer in text only; the reviewer runs
   only when the customer accepts.

## Provenance tags
| Tag | Meaning | Who may set it |
|---|---|---|
| explicit | PRD states it; quote is the evidence | agent |
| confirmed | customer agreed to a read-back; evidence quotes the customer's answer and cites its RB-ID | agent, only after agreement |
| assumed | inferred; needs customer sign-off | agent |
| open | ambiguous or unresolved; carries the question | agent |

## Rules
- Never promote `assumed` → `confirmed` on the agent's own evidence; only
  a customer-confirmed read-back promotes, and a `confirmed` tag without a
  read-back-log entry is invalid.
- Requirement and constraint IDs are permanent: never renumber, reuse, or delete. Editing
  a customer-confirmed section requires a fresh read-back in the same
  session.
- Never present an unnamed technology product as a PRD requirement; leave
  the decision `open` with candidate options.
- Never create, update, or close beads; output the derivation-ready list
  and stop. The customer issues bead creation explicitly.
- Keep the customer's own words in the problem statement; jargon belongs
  in capability terms, never in read-backs.

## Done when
- Every requirement is `explicit`/`confirmed` or explicitly parked `open`,
  each with quoted evidence.
- Every section-4 decision is `confirmed` (with its one RB-ID in the RB-ID column),
  `agent-default` awaiting sign-off, or `open` with the customer's
  deferral recorded in the read-back log.
- The changelog reflects this run's unchanged/new/changed/removed R-IDs and C-IDs.
- The derivation-ready list references only existing R-IDs and C-IDs.
- The brief contains every template section, and a fresh session can
  derive plans and skill selections from it without re-asking any
  question the customer already answered or explicitly deferred.
