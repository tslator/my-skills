---
name: arch-evidence-model
description: Use when a diagram must reflect an existing system and inputs are requirements, source code, configuration, or documentation. Covers extracting elements, relationships, boundaries, and constraints and separating confirmed facts from assumptions with evidence locations. Not for auditing finished diagrams (see arch-review-assumptions), viewpoint choice (see arch-viewpoints), evidence comparison of existing diagrams (see arch-validate-implementation-evidence).
---

# Extract an Evidence-Based Architecture Model

## Scope
In: supplied requirements, source code, configuration, deployment manifests, and
documentation; the output is a model of elements, relationships, boundaries, and
constraints ready for diagramming.
Out (see other skills): auditing finished diagrams → `arch-review-assumptions`;
systematic re-check of an existing diagram against code →
`arch-validate-implementation-evidence`; viewpoint choice → `arch-viewpoints`.

## Workflow
1. **Inventory the inputs.** List every supplied artifact with its version or
   commit. Note explicitly what was *not* supplied — missing inputs become the
   boundary of what may be asserted.
2. **Extract elements.** For each candidate component, service, store, or actor
   record a row in the evidence ledger (below). One row per element.
3. **Extract relationships.** Calls, data flows, containment, and ownership.
   A relationship needs the same evidence class as an element; "the API probably
   calls the billing service" is an assumption until a call site, config entry,
   or document says so.
4. **Extract boundaries and constraints.** Deployment boundaries, ownership
   teams, protocol constraints, mandated technologies. Constraints are recorded
   verbatim with their source, never paraphrased into convenience.
5. **Classify every row.** `fact` (citable in an input), `assumption` (inferred,
   stated), or `unknown` (open question). Never silently promote unknown to
   assumption or assumption to fact.
6. **Verify**: re-read the ledger; every `fact` row must survive "show me the
   line" — a specific file, section, or config key.

## Evidence ledger

| Element / relation | Kind | Evidence | Status |
|---|---|---|---|
| `orders-api → payments` (HTTP POST /charges) | relation | `orders/handlers.py:88` | fact |
| `payments → ledger-db` | relation | `docker-compose.yml` env | fact |
| `payments → fraud-svc` | relation | inferred from docs only | assumption |
| retry policy on `orders → payments` | constraint | not found | unknown |

## Evidence strength

Order inputs by trust when they conflict, and record the conflict instead of
picking silently:

1. running configuration and manifests,
2. source code at a pinned commit,
3. generated schema dumps,
4. design documents (dated — check staleness),
5. verbal statements and tickets.

## Rules
- Never invent element or relation names; if a name is guessed, the row is an
  `assumption` and says what it was guessed from.
- Never present a model containing `assumption` or `unknown` rows without
  labeling them in the diagram (legend or dashed style).
- When two trusted sources disagree, record both rows and the disagreement;
  reconciliation is a decision for the requester, not the extractor.
- Do not extend the model past the supplied inputs; ask before browsing
  additional systems.

## Done when
- Every element, relation, boundary, and constraint destined for the diagram has
  a ledger row with a status.
- Every `fact` row cites a concrete location (file:line, config key, doc
  section) that a fresh session can open and verify.
- All conflicts between sources are recorded, not resolved silently.
- The requester has seen the `assumption` and `unknown` lists.
