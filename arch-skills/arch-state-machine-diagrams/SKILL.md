---
name: arch-state-machine-diagrams
description: Use when modeling states, events, guards, and transitions. Covers hierarchical and concurrent states and explicit entry and exit behavior. Not for Mermaid or PlantUML state syntax (see arch-mermaid-design-diagrams, arch-plantuml), embedded deadline modeling (see arch-timing-lifecycle-views).
---

# Create State Machine Diagrams

## Scope
In: an entity (order, connection, job, device) whose lifecycle in response to
events must be modeled.
Out (see other skills): tool syntax → `arch-mermaid-design-diagrams`,
`arch-plantuml`; procedural control flow → `arch-activity-diagrams`; timing
constraints and deadlines → `arch-timing-lifecycle-views`.

## Workflow
1. **Enumerate real states from evidence.** States are observably different
   conditions with different allowed events — not code flags. Source them from
   status columns, enum definitions, or event logs (see `arch-evidence-model`).
   Two "states" that allow identical events are one state.
2. **Write transitions as `source -- event [guard] / action --> target`.**
   Event is what happens, guard is the condition, action is what the system
   does. Omitting the guard when one exists in code hides bugs (e.g.,
   `pay [paymentMethod != null]`).
3. **Mark initial (`[*] →`) and final (`→ [*]`) states.** Every reachable state
   must have an exit or be explicitly a trap; a state with no outgoing
   transition and no final marker is a suspected deadlock — label it.
4. **Use entry/exit behavior explicitly.** `entry / notifyCustomer`,
   `exit / releaseLock` on the state, not scattered on transitions, when the
   behavior belongs to entering or leaving the state itself.
5. **Compose when states explode:**
   - *hierarchical (nested) states*: `Paid` containing `AwaitingPickup`,
     `Shipped` — shared transitions attach to the parent;
   - *concurrent regions*: orthogonal regions (e.g., `DeliveryStatus` while
     `PaymentStatus`) separated by a bar — each region completes independently.
6. **Verify**: build the transition table (state × event); every cell is either
   a transition or an explicit "ignored/error"; compare against code switch
   blocks or status enums (see `arch-validate-implementation-evidence`).

## Transition table template

| State \ Event | pay | ship | cancel | timeout |
|---|---|---|---|---|
| Pending | → Paid | — | → Canceled | → Expired |
| Paid | — | → Shipped | → Refunding | — |
| Shipped | — | — | error | — |

## Rules
- Never draw an eventless arrow between two states except internal completion
  or `done/activity` — unlabeled transitions are untestable (see
  `arch-validate-notation-semantics`).
- Never model a state that no evidence shows (no enum value, no log line)
  without labeling it proposed (see `arch-current-future-state`).
- Never use a state machine for multi-actor message ordering; that is
  `arch-sequence-diagrams`.
- Never let guards on sibling transitions overlap ambiguously; exactly one
  fires per event.

## Done when
- Every state traces to evidence or is labeled proposed.
- Every transition carries event, guard (when conditional), and action (when
  non-trivial).
- Nested and concurrent regions are used where flat states exceeded ~8.
- The transition table is complete, including ignored/error cells.
