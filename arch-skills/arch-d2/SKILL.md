---
name: arch-d2
description: Use when writing D2 source for declarative architecture views. Covers containers, labeled connections, and selecting only free/open-source layout engines and extensions. Not for notation semantic validation (see arch-validate-notation-semantics), version pinning of the toolchain (see arch-reproducible-rendering).
---

# Author and Render D2 Diagrams

## Scope
In: D2 (declarative diagramming) source for architecture views — nested
containers, labeled connections, icon/shape styling.
Out (see other skills): semantic validation of elements and arrows →
`arch-validate-notation-semantics`; Graphviz DOT mechanics → `arch-graphviz`; PlantUML UML
syntax → `arch-plantuml`; toolchain pinning → `arch-reproducible-rendering`.

## Workflow
1. **Install the open-source CLI pinned.** D2's core is free/open-source
   (mpl license) and ships as a single `d2` binary; pin the version and
   record it (see `arch-reproducible-rendering`). Note: some D2 *cloud*
   features are proprietary — this skill uses the local CLI only (see
   `arch-tooling-selection` free/open-source filter).
2. **Choose the layout engine deliberately:**
   - `dagre` — built-in, default, hierarchical; fine for most architecture
     views and needs no extra dependency;
   - `ELK` — built-in since later versions, better nested-container layout;
   - `TALA` — proprietary, **excluded** by the free/open-source-only rule;
   - `neat` and others — check each extension's license before use (see
     `arch-asset-licensing`).
   Record `--layout` in the render command and source header.
3. **Express structure with nested containers.** D2's core idiom:
   `vpc: { orders-api; payments; }` — containers nest to any depth and map
   naturally to zones/boundaries (see `arch-viewpoints` for level rules).
   Connection labels carry meaning: `orders-api -> payments: POST /charges`.
4. **Style with shapes and classes.** Built-in shapes (`service`, `database`,
   `queue`, `person`, `cloud`) carry semantic defaults; define `classes:`
   blocks for project conventions (`assumption: { style.stroke-dash: 3 }`)
   and `sketch: true` for exploratory looks (see `arch-visual-conventions`).
5. **Icons: provenance matters.** `icon: ./x.png` embeds external images —
   use only freely licensed icons and record their source (see
   `arch-asset-licensing`).
6. **Render**: `d2 in.d2 out.svg --layout=dagre` (also `-t` for dark mode,
   `--sketch`, `--scale`). Verify output exists and is nonempty (see
   `arch-validate-syntax-rendering`).
7. **Verify**: re-render is stable; every container nests real boundaries;
   every connection label states mechanism; classes cover every custom style
   (legend = the `classes:` block plus shape meanings).

## Skeleton

```d2
# billing.d2 — layout: dagre, d2 v0.6.x
classes: {
  assumption: { style.stroke-dash: 3 }
}
vpc: Billing VPC {
  orders-api: Orders API { shape: service }
  payments: Payments Service { shape: service }
  ledger: Ledger DB { shape: database }
}
stripe: Stripe { shape: cloud; icon: ./icons/stripe.svg }
orders-api -> payments: POST /charges
payments -> ledger: SQL
payments -> stripe: HTTPS { style.stroke-dash: 3; class: assumption }
```

## Rules
- Never use the proprietary TALA engine or D2 Cloud features; local CLI +
  free engines only (step 2, see `arch-tooling-selection`).
- Never embed icons without recorded provenance (see `arch-asset-licensing`).
- Never let containers encode two different abstraction levels in one view
  (see `arch-viewpoints`).
- Never assume every host renders D2 natively — most Markdown hosts do not;
  ship rendered SVG and keep `.d2` as source (see
  `arch-diagram-docs-integration`).

## Done when
- CLI version and `--layout` engine are recorded and free/open-source.
- Containers mirror real boundaries at one abstraction level.
- Every connection carries a mechanism label; custom styles live in classes.
- Renders are stable, nonempty, and shipped with editable `.d2` source.
