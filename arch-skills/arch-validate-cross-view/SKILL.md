---
name: arch-validate-cross-view
description: Use when multiple diagrams must agree with each other. Covers reconciling names, responsibilities, interfaces, boundaries, and deployment mappings across structural, behavioral, data, and infrastructure views. Not for single-view notation checks (see arch-validate-notation-semantics), comparison against code (see arch-validate-implementation-evidence).
---

# Validate Consistency Across Views

## Scope
In: a set of diagrams (context/container/component, sequence, data,
deployment) that reference the same system and must agree.
Out (see other skills): per-view notation correctness →
`arch-validate-notation-semantics`; diagram-vs-code checks →
`arch-validate-implementation-evidence`; single-diagram splitting →
`arch-large-diagrams`.

## Workflow
1. **Build the identity table first.** Extract every named element from every
   view into one table: name, views it appears in, stated responsibility,
   owner. This table is the reconciliation artifact (a spreadsheet or a
   markdown table beside the diagrams; generation aids exist in
   `arch-generate-from-inputs`).
2. **Hunt naming divergence — the top defect.** `Orders API` vs `orders-api`
   vs `Order Service` across views is one element drifting or two elements
   conflated; decide which and fix at the source views, not the table (see
   `arch-viewpoints` shared-identity rule).
3. **Check responsibility and interface agreement.** An element's container-
   view responsibility and its component-view interfaces must be compatible;
   a service that "owns order state" in one view and reads it via API in
   another is a contradiction to resolve (see `arch-c4-component-views`).
4. **Check boundary and containment consistency**: elements inside the same
   boundary in one view do not appear outside it in another; deployment views
   reference container-view names, not new logical elements (see
   `arch-uml-deployment-views`).
5. **Check behavioral views against their structural parent**: sequence
   lifelines, state-machine owners, and saga participants must exist in the
   structural view at the same abstraction level — invented mid-behavior
   elements are findings (see `arch-sequence-diagrams`).
6. **Check data↔structure mappings**: ER/logical entities map to stores
   drawn in container views; a store in the topology with no data-view
   counterpart (or vice versa) is either missing evidence or dead weight (see
   `arch-er-diagrams`, `arch-persistence-replication-views`).
7. **Produce a divergence report**: `element | views | divergence | decision`
   — each row ends as a fix in a source view, a deliberate rename with
   mapping note, or an accepted difference with a stated reason. Silent
   reconciliation is forbidden; the report is the audit trail.

## Identity table template

| Element | Views seen in | Divergence | Decision |
|---|---|---|---|
| Orders API | ctx, cont, seq | seq calls it "order-svc" | rename in seq |
| Ledger DB | cont, er, deploy | er shows `ledger`, deploy `ledger-db` | alias note |
| fraud-svc | cont only | absent from data views | confirm: no store? |

## Rules
- Never reconcile by editing only the table; the source views carry the fix
  (step 7).
- Never accept "same thing, different name" without a recorded alias mapping
  (step 2).
- Never run this check against code; that is a different evidence class (see
  `arch-validate-implementation-evidence`).
- Never let the identity table go stale with the views; regenerate per
  review round (see `arch-current-future-state`).

## Done when
- The identity table covers every named element in every view.
- All naming divergences are resolved or aliased with recorded decisions.
- Boundaries, interfaces, and behavioral participants agree with their
  structural parents.
- The divergence report shows a decision for every row.
