---
name: arch-class-diagrams
description: Use when modeling classes, interfaces, and static structure in UML. Covers attributes, operations, visibility, multiplicity, inheritance, realization, and association, aggregation, and composition. Not for Mermaid or PlantUML class syntax (see arch-mermaid-design-diagrams, arch-plantuml), package-level dependencies (see arch-package-diagrams).
---

# Create Class Diagrams

## Scope
In: a design or code region whose static structure (classes, interfaces, and
their relationships) must be modeled.
Out (see other skills): the concrete syntax in Mermaid/PlantUML →
`arch-mermaid-design-diagrams`, `arch-plantuml`; namespace/module dependencies
→ `arch-package-diagrams`; instance snapshots → `arch-composite-and-object-diagrams`.

## Workflow
1. **Fix the diagram's question.** A design class diagram for a new feature and
   a reverse-engineered diagram of 40 existing classes need different content;
   list only classes that answer the question (see `arch-diagram-purpose`).
2. **Classify each relationship precisely — the semantics differ:**
   - *association*: plain collaboration, name it and add multiplicity (`1`,
     `0..1`, `1..*`, `{ordered}`);
   - *aggregation* (open diamond): whole/part without lifecycle control;
   - *composition* (filled diamond): whole owns part lifecycle — part cannot
     outlive the whole;
   - *generalization*: inheritance, subtype substitutability;
   - *realization* (dashed triangle): interface implementation.
   Choosing "an arrow" instead of one of these is the top source of lying
   diagrams.
3. **Show visibility and multiplicity where they matter.** `+`, `-`, `#`
   visibility and `1..*` ends carry the contract; omit member bodies unless
   the operation signature is the point.
4. **Model interfaces as contracts.** List the operations callers rely on;
   realization arrows connect implementors. Mark `<<interface>>`,
   `<<abstract>>`, `<<utility>>` stereotypes explicitly.
5. **Direction discipline.** Navigation arrows show who knows who; a plain
   association line means bidirectional. Do not draw navigability you have not
   verified in code (see `arch-evidence-model`).
6. **Verify**: for each composition, ask "does the part die with the whole?" —
   if unsure, downgrade to aggregation and label the uncertainty; re-read
   multiplicities against the code or requirements.

## Relationship cheat sheet

| Notation | Meaning | Lifecycle |
|---|---|---|
| `A —— B` | association | independent |
| `A ◇— B` | aggregation | independent |
| `A ◆— B` | composition | B destroyed with A |
| `A △—— B` | generalization | — |
| `A △┄┄ B` | realization | — |
| `A ──▶ B` | dependency (uses) | independent |

## Rules
- Never use composition to mean "contains a field"; it is a lifecycle claim
  (see `arch-validate-notation-semantics`).
- Never draw more than ~10 classes per diagram; larger structure is a package
  view (see `arch-package-diagrams`) or gets split (see `arch-large-diagrams`).
- Never invent member names when reverse-engineering; copy them from source
  (see `arch-evidence-model`).
- Never mix design intent and as-built code in one diagram without labeling
  which classes are proposed (see `arch-current-future-state`).

## Done when
- Every relationship is one of the five UML kinds, not a generic arrow.
- Multiplicities and navigability match the code or the stated design intent.
- Stereotypes mark interfaces, abstracts, and utilities explicitly.
- The diagram answers its stated question and nothing else.
