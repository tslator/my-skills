---
name: arch-current-future-state
description: Use when diagrams must track ownership, review status, decisions, and migration stages over time. Covers labeling current, proposed, transitional, and retired elements explicitly. Not for defining acceptance criteria (see arch-acceptance-criteria), auditing assumptions (see arch-review-assumptions).
---

# Maintain Current-State and Future-State Views

## Scope
In: diagrams that live alongside an evolving system — they must show what is
true now, what is planned, what is mid-migration, and what is retired, plus
the ownership, review status, and decisions attached to each.
Out (see other skills): the diagram's acceptance bar → `arch-acceptance-criteria`;
auditing unsupported claims → `arch-review-assumptions`; visual convention
definitions → `arch-visual-conventions`.

## Workflow
1. **Fix the state vocabulary — four labels, always explicit:**
   - `current` — verified in production today (evidence-dated);
   - `proposed` — approved or draft design, not yet built;
   - `transitional` — exists only during a migration (with its removal
     trigger: "until payments v2 cutover");
   - `retired` — kept for historical reference, clearly dead.
   Every element and edge in a lifecycle-aware diagram carries exactly one.
   An unlabeled element in a diagram that contains any non-current content
   silently reads as current — the most damaging default there is.
2. **Choose the representation per audience.** Two current states plus a
   target usually means *separate diagrams* (current view, target view) with
   a migration view between them — not one diagram with four styles of
   everything (see `arch-large-diagrams`). Combined views are acceptable
   only when the delta is small enough that labels stay legible.
3. **Draw migration stages as ordered views**: stage 1/2/3 diagrams sharing
   element identities, each stage's transitional elements marked with what
   replaces what (`legacy-gw → transitional → api-gw`); the sequence answers
   "what can I still depend on in Q3?" (see `arch-validate-cross-view` for
   identity continuity across stages).
4. **Attach the governance metadata block** to each maintained diagram:
   owner (person/team), status (`draft / under review / approved /
   superseded`), last-verified date with evidence reference, and links to
   the decisions that shaped it (ADR numbers or decision-log rows). A
   diagram without an owner has nobody to fix it when reality moves.
5. **Supersede, don't edit history.** When a target becomes current, the
   old current-state diagram is re-labeled (its elements become `retired`
   or roll into the new current view) and the decision that authorized the
   change is cited; the file history plus the status block tell the story
   (see `arch-diagram-source-control`).
6. **Schedule staleness checks.** Every maintained diagram carries a
   review cadence tied to its volatility (cloud topology: monthly; domain
   model: quarterly); at review, re-verify `current` claims against
   evidence — a claim that fails verification is downgraded to `unverified`
   and enters the assumption register (see `arch-review-assumptions`,
   `arch-validate-implementation-evidence`).
7. **Verify**: no element lacks a state label in a lifecycle view; the
   metadata block is complete and dated; transitional elements name their
   removal trigger; superseded diagrams are marked superseded with a
   pointer to their replacement.

## Status block template

```text
Owner: payments-team · Status: approved (ADR-118)
Last verified: 2026-11-28 vs deploy-412 + prod traces
Review cadence: monthly · Next: 2026-12-28
```

## State labeling reference

| State | Visual (per legend) | Caption rule |
|---|---|---|
| current | solid, normal fill | evidence date required |
| proposed | dashed border + tag | decision/ticket cited |
| transitional | hatched + tag | removal trigger stated |
| retired | grayed + strikethrough style | superseded-by link |

## Rules

- Never mix states in one view without labels on every element (step 1).
- Never present a target architecture without the `proposed` tag —
  roadmaps get cited as runbooks (see `arch-review-assumptions`).
- Never delete a superseded diagram silently; mark and link it (step 5).
- Never let `current` claims age past their cadence unverified (step 6).

## Done when

- Every element and edge carries exactly one state label where the view
  is lifecycle-aware.
- Migration stages share identities and each transitional element names
  its removal trigger.
- Status block (owner, review status, decisions, last-verified) is complete.
- Superseded views point at their replacements; cadence is scheduled.
