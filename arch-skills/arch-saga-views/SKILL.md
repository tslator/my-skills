---
name: arch-saga-views
description: Use when showing transaction scopes, orchestration or choreography, and failure handling across services. Covers compensating actions, idempotency boundaries, and partial-failure paths. Not for resilience policy diagrams (see arch-resilience-views), event routing topology (see arch-event-driven-views).
---

# Create Transaction and Saga Views

## Scope
In: a business transaction spanning multiple services (booking, checkout,
fulfillment) whose coordination must be visualized.
Out (see other skills): retry/timeout/circuit-breaker policy →
`arch-resilience-views`; topic/queue plumbing → `arch-event-driven-views`;
single-service call chains → `arch-sequence-diagrams`; storage consistency →
`arch-persistence-replication-views`.

## Workflow
1. **Name the transaction and its scope.** One saga per diagram: "hotel
   booking = reserve room + reserve flight + charge card". State the scope
   boundary — which services participate and where the transaction begins and
   ends (see `arch-diagram-purpose`).
2. **Declare the coordination style, because the picture differs:**
   - *orchestration*: a central orchestrator owns the sequence — draw it as
     the hub with ordered arrows to participants;
   - *choreography*: no hub — services react to events; draw the event chain
     (cite channels via `arch-event-driven-views`, but this view shows the
     transaction logic, not the broker topology).
   Mixing both styles in one saga is a finding; if real, draw both roles and
   label them.
3. **Number the happy-path steps** (1 reserve room, 2 reserve flight, 3
   charge) so compensation order is readable.
4. **Draw compensation explicitly.** For every forward step, its compensating
   action (cancel room, refund flight) as a paired, distinctly styled edge
   labeled `compensate:`. A step with no compensator is either non-compensable
   (money already moved — flag it) or missing (flag it too).
5. **Mark idempotency boundaries**: which steps are retry-safe (idempotency
   key, natural dedup) and which are not. Retrying a non-idempotent step is
   the double-charge bug; the diagram should make that step visually loud (see
   `arch-review-assumptions` when unverified).
6. **Draw partial-failure paths**: where the saga can abort, which
   compensations run, and in what reverse order; include the "compensation
   itself failed" path — it needs human intervention and deserves a marker.
7. **Verify**: for each forward step ask "what undoes it, and is that undo
   itself safe to repeat?"; every answer must be visible on the view.

## Notation template

| Element | Style |
|---|---|
| forward step `2 reserve flight` | solid numbered arrow |
| compensation `compensate: refund` | dashed reverse arrow |
| non-compensable step | bold border + `⚠ irreversible` |
| idempotency key present | `idem: bookingId` label |
| manual-intervention exit | note node `→ ops queue` |

## Rules
- Never draw a saga without compensation edges, or without marking which
  steps are irreversible; a happy-path-only saga is a sequence diagram (see
  `arch-sequence-diagrams`).
- Never imply exactly-once completion; sagas guarantee eventual consistency
  or a flagged exception — caption the guarantee actually designed (see
  `arch-event-driven-views` delivery labels).
- Never mix two sagas in one diagram; shared services appear in both views
  with identical names (see `arch-validate-cross-view`).
- Never present an assumed orchestrator or assumed compensator as fact;
  unverified steps are labeled (see `arch-evidence-model`).

## Done when
- Coordination style (orchestration/choreography) is declared and drawn.
- Every forward step has a compensator or an `irreversible` flag.
- Idempotency boundaries are marked per retryable step.
- Partial-failure and failed-compensation paths are drawn with reverse order.
