---
name: arch-layout-routing
description: Use when a diagram is readable but visually tangled. Covers reducing crossings and bends, aligning related elements, preserving meaningful grouping, and tuning automatic layouts without changing architectural meaning. Not for arrow semantics (see arch-visual-conventions), splitting oversized diagrams (see arch-large-diagrams).
---

# Optimize Layout and Routing

## Scope
In: a diagram whose content is correct but whose layout fights the reader:
crossing edges, wandering bends, scattered related elements.
Out (see other skills): what arrows mean → `arch-visual-conventions`; too
much content for one view → `arch-large-diagrams`; viewpoint choice →
`arch-viewpoints`.

## Workflow
1. **Fix the reading direction first.** The dominant flow (requests
   left→right, hierarchy top→bottom) should be the layout's spine; most
   tangles are content fighting its natural direction. State the chosen
   direction and keep it across the set (see `arch-visual-conventions`).
2. **Rank elements by role, then place in bands**: entry points, core
   services, stores, externals. Related elements (a service and its store)
   sit adjacent; the reader's eye should travel with the story, not hunt.
3. **Reduce crossings before bends.** Crossing minimization is mostly
   reordering: swap sibling order along the spine, mirror symmetric
   subgraphs, and pull shared elements (auth, config) to a side band so
   they stop slicing the middle. One shared box crossing the whole diagram
   is a placement bug, not a routing bug.
4. **Route edges honestly.** A bend may avoid a crossing but must not imply
   a different relationship: never reverse an arrow, never let an edge pass
   *through* a boundary frame (it reads as containment), and never let an
   edge hug a parallel edge so closely they read as merged (see
   `arch-visual-conventions`).
5. **Tune automatic layout without lying.** In DOT: `rankdir`, `rank=same`,
   `nodesep`/`ranksep`, invisible edges (`style=invis`) to align rows,
   `weight=` to pull important edges straight. In Mermaid/D2: declaration
   order, subgraph order, direction hints. The rule: layout knobs may move
   things; they may never add, remove, or redirect a relationship (see
   `arch-graphviz` engine choice).
6. **Preserve meaningful grouping under re-layout.** If an automatic engine
   scatters a cluster that belongs together, re-cluster (subgraph,
   `rank=same`, D2 container) rather than hand-placing coordinates that
   will rot (see `arch-diagrams-net` for when manual placement is the tool).
7. **Verify**: a reader traces the main path in one sweep without backtracking;
   diff the *relationship set* before/after tuning — identical edges and
   containment, or the "cleanup" changed meaning (see
   `arch-validate-cross-view`).

## Tuning reference

| Symptom | First move |
|---|---|
| spine zigzags | fix direction + `rank=same` bands |
| one edge crosses everything | move shared element to side band |
| cluster scattered by engine | subgraph/`rank=same`/container |
| edges merge visually | increase `nodesep`, reroute with bends |
| labels collide | shorten labels or move to legend |

## Rules
- Never change a relationship to improve layout (step 4–5 are hard limits).
- Never hand-code coordinates in auto-layout tools; use constraints (step 5).
- Never tune past legibility: fewer crossings at the cost of reading order
  is a loss (step 7).
- Never re-layout a reviewed diagram without re-diffing the relationship set
  (step 7, see `arch-diagram-source-control`).

## Done when
- Reading direction is stated and the main path sweeps in one pass.
- Crossings minimized by reordering, not arrow surgery.
- Automatic-layout constraints replace hand coordinates where the tool is
  automatic.
- The before/after relationship diff is empty.
