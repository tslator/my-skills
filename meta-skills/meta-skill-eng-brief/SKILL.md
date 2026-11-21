---
name: meta-skill-eng-brief
description: Use when a PRD or customer conversation must be turned into an engineering-level brief that plans, skill selection, and task tracking derive from. Covers interview rounds with plain-language read-backs, requirement IDs with provenance tags, capability-versus-technology separation, decision log, delta re-runs, and a derivation-ready task list. Not for skill enablement (see meta-skill-library-admin).
---

# Engineering Brief Interview

## Scope
In: PRD or customer conversation → `docs/eng-brief.md` bridge document;
interview rounds with read-backs; requirement IDs and provenance tags;
delta re-runs; derivation-ready task list.
Out (see other skills): skill enablement → `meta-skill-library-admin`;
task tracking → the beads (`bd`) workflow; skill authoring → library root
`SKILL_TEMPLATE.md`.

## Inputs and artifact
- **PRD**: a file path or pasted text. The brief lives at
  `docs/eng-brief.md` in the project repo; create `docs/` if missing.
- **Template**: `eng-brief-template.md` next to this file. Copy its
  structure verbatim into the brief and fill every placeholder.
- **Capability vocabulary**: derive terms from the `Covers` clauses in
  each `<subject>-skills/taxonomy.csv`; record the terms used in brief
  section 8. Never author a standalone vocabulary.

## Workflow
1. **Ingest**: read the PRD and, if present, the existing brief. A brief
   exists → delta mode (step 6); none → first-run mode.
2. **Extract**: one requirement per distinct need. Quote the PRD evidence
   verbatim. Tag each `explicit` (PRD states it), `assumed` (inferred),
   or `open` (ambiguous — attach the exact question). Never silently
   resolve an ambiguity into a requirement.
3. **Separate capability from product**: "relational storage" is a
   requirement; "Postgres" is a technology decision. A PRD that names no
   product leaves that decision `open` in section 4 — never choose one
   without the customer.
4. **Interview**: ask only `open` items and `assumed` items needing
   sign-off, one batch per round, phrased for a non-technical customer.
5. **Read-back gate**: after each round, restate the outcomes as "What I
   hear you saying is …" bullets. Only items the customer agreed to may
   be tagged `confirmed`. Do not write the brief until every item is
   `explicit`/`confirmed` or parked as `open`.
6. **Delta re-run**: re-read PRD + brief; classify every requirement
   unchanged / new / changed / removed; re-interview only changed, new,
   or newly-open items; append a changelog entry. Removed requirements
   keep their ID with status `removed`.
7. **Emit brief**: assign stable IDs `R-001`… in order of first
   appearance; never renumber, reuse, or delete an ID.
8. **Derivation-ready list**: propose work items keyed to requirement
   IDs. Stop there — never create or modify beads yourself.
9. **Verify**: every requirement has an ID, provenance tag, and evidence;
   the changelog matches this run's diff; every template section is
   present.

## Provenance tags
| Tag | Meaning | Who may set it |
|---|---|---|
| explicit | PRD states it; quote is the evidence | agent |
| confirmed | customer agreed to a read-back | agent, only after agreement |
| assumed | inferred; needs customer sign-off | agent |
| open | ambiguous or unresolved; carries the question | agent |

## Rules
- Never promote `assumed` → `confirmed` on the agent's own evidence; only
  a customer-confirmed read-back promotes.
- Requirement IDs are permanent: never renumber, reuse, or delete. Editing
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
- The changelog reflects this run's unchanged/new/changed/removed IDs.
- The derivation-ready list references only existing requirement IDs.
- The brief contains every template section, and a fresh session can
  derive plans and skill selections from it without re-asking the
  customer.
