---
name: arch-use-case-diagrams
description: Use when showing actors, system scope, and user goals. Covers goal identification and appropriate include or extend relationships without substituting implementation workflows. Not for the workflows themselves (see arch-activity-diagrams), scoping questions (see arch-diagram-purpose).
---

# Create Use Case Diagrams

## Scope
In: the system boundary and the goals its actors pursue; the output is a
use-case view of scope, not behavior.
Out (see other skills): how a goal is achieved step-by-step →
`arch-activity-diagrams`; who calls what at runtime →
`arch-sequence-diagrams`, `arch-service-api-views`; stakeholder questions →
`arch-diagram-purpose`.

## Workflow
1. **Identify actors from interactions, not org charts.** An actor is a role
   that has a goal against the system (Customer, Fraud Analyst, Payment
   Provider, Scheduler). A system you call is an actor only when it initiates
   or collaborates on a goal (see `arch-evidence-model`).
2. **Write use cases as user goals.** "Place Order", "Refund Purchase",
   "Generate Monthly Statement" — verb-noun, one complete goal each. A use
   case that describes steps ("click Add to Cart") is a workflow leaking in;
   push it to `arch-activity-diagrams`.
3. **Draw the system boundary** enclosing the use cases; actors sit outside
   it. The boundary is the scope answer: what the system does and does not do
   (see `arch-c4-landscape-context` for the system-level view this pairs with).
4. **Add relationships only where they carry meaning:**
   - `<<include>>`: the base use case *always* invokes the included one
     (authentication, tax calculation) — extract to avoid duplication;
   - `<<extend>>`: an optional, conditional addition at an extension point
     ("Apply Loyalty Discount" extends "Place Order" when loyalty exists);
   - generalization: shared actor or use-case behavior (Corporate Customer
     generalizes Customer).
   Overusing include/extend is the classic failure — a plain association is
   often enough.
5. **Keep granularity uniform.** All use cases at "user goal" level (each
   meaningful to the actor). Sub-goal details belong in their own diagrams
   (see `arch-large-diagrams`).
6. **Verify**: every use case states a goal an actor can name as success;
   every actor has at least one goal; no use case is a feature-menu fragment.

## Anti-patterns

| Anti-pattern | Fix |
|---|---|
| Use cases as screens ("Login Screen") | restate as goal ("Authenticate") |
| Everything `<<include>>` everything | plain association unless always-invoked |
| Internal jobs as actors ("cron") | Scheduler actor with goal "Reconcile Daily" |
| Arrows showing flow order | use-case edges show participation, not sequence (see `arch-activity-diagrams`) |

## Rules
- Never draw arrows that imply temporal order; use-case associations are not
  sequence (see `arch-sequence-diagrams`).
- Never place implementation components inside the boundary; use cases are
  behavior contracts, not architecture (see `arch-c4-container-views`).
- Never invent actors without evidence of the interaction (see
  `arch-evidence-model`).
- Never mix system contexts in one boundary; two systems need two diagrams or
  a landscape view (see `arch-c4-landscape-context`).

## Done when
- Every use case names a complete user goal at uniform granularity.
- Every actor is evidence-backed and connected to at least one goal.
- include/extend/generalization each carry their defined meaning, or plain
  associations are used.
- The boundary answers the scope question the requester asked.
