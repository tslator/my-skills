---
name: arch-data-flow-diagrams
description: Use when modeling external entities, processes, stores, and directed data flows in DFD notation. Covers consistent notation and balanced decomposition levels. Not for threat annotations (see arch-threat-model-dfd), UML control flow (see arch-activity-diagrams).
---

# Create Data-Flow Diagrams

## Scope
In: a system or subsystem as seen through the data it moves and stores:
external entities, processes, data stores, and directed flows.
Out (see other skills): trust-boundary and threat annotation →
`arch-threat-model-dfd`; control flow and branching →
`arch-activity-diagrams`; lineage chains across pipelines →
`arch-data-lineage-views`.

## Workflow
1. **Pick one notation family and stick to it**: Yourdon/DeMarco (circles,
   labeled data in parentheses) or Gane/SONiSER (rounded boxes, table-shaped
   stores). Mixing shapes across levels breaks readability; legend the choice
   (see `arch-visual-conventions`).
2. **Enumerate the four element kinds:**
   - *external entity*: source or sink outside the system (customer, tax
     authority, third-party API);
   - *process*: transforms data (validate order, calculate invoice);
   - *data store*: data at rest (orders DB, archived reports);
   - *flow*: directed movement of named data between them.
3. **Name every flow with the data it carries** — "order + payment token", not
   "request". A flow named after its transport hides what leaks (see
   `arch-threat-model-dfd` for that follow-up).
4. **Level the decomposition.** Context diagram (level 0): one process box,
   all external entities. Level 1: the system's main processes. Level 2+:
   one level-1 process each. **Balance**: a child diagram's incoming and
   outgoing flows must exactly match its parent process's flows — unbalanced
   decomposition is the classic DFD defect.
5. **No process without input or output**, no store touched by nothing, no
   entity-to-entity or store-to-store direct flow — those are modeling errors
   (a flow always passes through a process).
6. **Verify**: run the balance check parent↔child for every decomposition, and
   the no-orphan checks above (see `arch-validate-notation-semantics`).

## Level discipline

| Level | Shows | Count |
|---|---|---|
| 0 (context) | system as one bubble + externals | 1 diagram |
| 1 | 5–9 major processes, stores, flows | 1 diagram |
| 2+ | one level-1 process expanded | as needed, balanced |

## Rules
- Never mix DFD notation families in one diagram or across a leveled set.
- Never leave a child diagram's flows unbalanced against its parent process.
- Never draw control flow (loops, decisions) in a DFD; branching belongs to
  `arch-activity-diagrams`.
- Never name flows vaguely ("data", "info"); name the payload (see
  `arch-evidence-model`).

## Done when
- One notation family is used and legended across all levels.
- Every flow carries a payload name and passes through a process.
- Every decomposition passes the parent↔child balance check.
- External entities, processes, and stores are complete for the system's
  real interfaces (see `arch-evidence-model`).
