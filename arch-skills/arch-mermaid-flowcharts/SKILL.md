---
name: arch-mermaid-flowcharts
description: Use when writing Mermaid flowchart source. Covers stable identifiers, subgraphs, labeled edges, consistent styles, and explicit legends for custom notation. Not for UML activity semantics (see arch-activity-diagrams), rendering setup (see arch-mermaid-rendering).
---

# Author Mermaid Flowcharts

## Scope
In: a viewpoint and element set already chosen (see `arch-viewpoints`), rendered
with Mermaid `flowchart`/`graph`.
Out (see other skills): UML activity semantics (guards, swimlanes as UML) →
`arch-activity-diagrams`; local rendering and CLI setup →
`arch-mermaid-rendering`; sequence/class/state/ER syntax →
`arch-mermaid-design-diagrams`; C4-style views → `arch-mermaid-architecture`.

## Workflow
1. **Declare direction deliberately.** `flowchart TD` for hierarchy or
   lifecycle, `flowchart LR` for pipelines and request flows. Pick by the story
   the diagram tells, not by default.
2. **Use stable, meaningful node ids.** `ordersApi` not `A`, `B`, `C`. Ids are
   what diffs, reviews, and cross-view identity checks operate on (see
   `arch-diagram-source-control`). Labels go in brackets: `ordersApi[Orders API]`.
3. **Group with subgraphs.** One subgraph per boundary (network zone, bounded
   context, layer). Give each a title; elements belong to exactly one subgraph
   unless the boundary itself is the point.
4. **Label every edge with its meaning.** `ordersApi -->|HTTP POST /charges| payments`.
   An unlabeled arrow forces the reader to guess; if every arrow means the same
   thing, say so in the caption instead of labeling each one.
5. **Style with `classDef`, define once, apply consistently.** One class per
   element kind (`service`, `store`, `external`, `assumption`). Custom shapes or
   colors require a legend node in the diagram itself.
6. **Verify**: render locally (see `arch-mermaid-rendering`) and re-read with
   the legend hidden — anything unexplainable without it is a missing label.

## Skeleton

```mermaid
---
title: Billing system (container view)
---
flowchart LR
  subgraph vpc["Billing VPC"]
    ordersApi[Orders API]:::service
    payments[Payments Service]:::service
    ledgerDb[(Ledger DB)]:::store
  end
  stripe{{"Stripe (external)"}}:::external
  ordersApi -->|POST /charges| payments
  payments -->|SQL| ledgerDb
  payments -.->|assumed HTTPS| stripe
  classDef service fill:#dbeafe,stroke:#1e40af;
  classDef store fill:#f3f4f6,stroke:#374151,shape:cylinder;
  classDef external fill:none,stroke-dasharray:4 3;
```

## Conventions

- `-->` solid: confirmed relationship; `-.->` dashed: assumption (mirror the
  evidence ledger status, see `arch-evidence-model`).
- `[( )]` cylinder for stores, `{{ }}` or `(( ))` for externals — then legend
  both.
- Keep one diagram per source file; the filename is the diagram name.
- Put the pinned Mermaid version in a source header comment.

## Rules
- Never encode meaning in color alone; pair every color with a label or shape
  (see `arch-accessible-diagrams`).
- Never reuse a node id across diagrams with a different meaning; shared ids
  mean shared elements (see `arch-validate-cross-view`).
- Never exceed ~15 visible nodes without splitting (see `arch-large-diagrams`).
- Never use HTML in labels when the target host runs strict security settings
  (see `arch-mermaid-host-compatibility`).

## Done when
- Every node id is meaningful and stable; every edge is labeled or covered by
  the caption.
- All custom shapes/colors are covered by an in-diagram legend.
- Assumption edges are visually distinct from confirmed ones and stated.
- The file renders with the pinned Mermaid version (see
  `arch-validate-syntax-rendering`).
