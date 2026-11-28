---
name: arch-er-diagrams
description: Use when modeling entities, attributes, relationships, and cardinality at conceptual or logical level. Covers optionality and separating conceptual concepts from logical schema structures. Not for physical tables and constraints (see arch-physical-schema-diagrams), Mermaid ER syntax (see arch-mermaid-design-diagrams).
---

# Create Conceptual and Logical ER Diagrams

## Scope
In: the domain's data — entities, their meaningful attributes, and
relationships with cardinality and optionality.
Out (see other skills): tables, keys, and constraints of a real schema →
`arch-physical-schema-diagrams`; Mermaid `erDiagram` syntax →
`arch-mermaid-design-diagrams`; data movement between stores →
`arch-data-lineage-views`.

## Workflow
1. **Declare the level in the caption.** *Conceptual*: business entities and
   relationships, minimal attributes, no keys. *Logical*: fully attributed with
   primary/candidate keys and resolved many-to-many, still independent of any
   DBMS. Mixing levels is the default failure mode here (see `arch-viewpoints`).
2. **Name entities as nouns the domain uses.** Evidence from requirements,
   API payloads, or existing schema dumps (see `arch-evidence-model`). Two
   names for one concept ("Client"/"Customer") is a question to resolve, not to
   draw twice.
3. **List only meaningful attributes.** Conceptual: the 2–4 attributes that
   define the entity. Logical: the full attribute set with types as domain
   types (`Money`, `Timestamp`), not column types (`varchar(17)`).
4. **Model every relationship with a verb and both readings.**
   `Customer ─ places ─▶ Order` reads forward "places" and backward
   "placed by"; state optionality and cardinality on both ends using one
   notation family (crow's foot or `1..*` UML-style) and legend it.
5. **Resolve weak entities and M:N honestly.** A weak entity (line item without
   its order) gets identifying relationships; a many-to-many either stays (at
   conceptual level) or becomes a junction entity (at logical level) — never a
   silent comma-separated column.
6. **Verify**: read every relationship aloud in both directions; for each, ask
   "can one X exist without a Y?" — the answer must match the drawn optionality
   (see `arch-validate-notation-semantics`).

## Cardinality quick reference (crow's foot)

| Mark | Reading |
|---|---|
| `||` | exactly one |
| `|o` | zero or one |
| `}|` | one or many |
| `}o` | zero or many |

## Level discipline

| Question | Conceptual | Logical |
|---|---|---|
| Primary keys shown | no | yes |
| FK/junction entities | no | yes |
| DBMS types (`int4`) | no | no — that is `arch-physical-schema-diagrams` |
| Audience | domain experts | data designers |

## Rules
- Never invent attribute names when a schema or API exists; copy them (see
  `arch-evidence-model`).
- Never draw a relationship without cardinality and optionality on both ends;
  a bare line means nothing checkable.
- Never mix crow's foot and `1..*` notations in one diagram.
- Never present a logical model as the implemented schema; physical truth
  comes from `arch-physical-schema-diagrams`.

## Done when
- Caption declares conceptual or logical level.
- Every relationship has a verb and both-end cardinality/optionality in one
  notation family.
- Logical-level diagram (if produced) has keys and resolved M:N.
- Entity and attribute names trace to evidence or are labeled proposed.
