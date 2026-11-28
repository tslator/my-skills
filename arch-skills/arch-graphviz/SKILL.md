---
name: arch-graphviz
description: Use when writing DOT source for dependency, call, and topology graphs. Covers clusters, attributes, and choosing suitable layout engines. Not for UML notation semantics (see the matching notation skill), coupling analysis (see arch-package-diagrams).
---

# Author and Render Graphviz Diagrams

## Scope
In: DOT/Graphviz source for graphs where automatic layout carries the
meaning: dependency graphs, call graphs, state-like transition maps, and
topology views.
Out (see other skills): UML semantics (what an arrow *means*) → the matching
notation skill; package coupling findings → `arch-package-diagrams`; layout
philosophy for hand-placed views → `arch-layout-routing`; other toolchains →
`arch-d2`, `arch-plantuml`.

## Workflow
1. **Choose the layout engine per graph shape — this is the skill's core
   rule:**
   - `dot` — hierarchical/DAG-shaped graphs (dependencies, call flow);
   - `neato` — undirected/network topology where proximity matters;
   - `fdp` — force-directed for large loose graphs;
   - `twopi` — radial (one hub, many spokes);
   - `osage`/`sfdp` — large clustered graphs.
   The same DOT renders differently per engine; state the engine in the
   source header and pin it (see `arch-reproducible-rendering`).
2. **Encode structure with attributes, not coordinates.** Use `digraph` with
   meaningful node ids, `label` for display text, `rankdir=LR` for pipelines,
   `rank=same` to align layers. Avoid `pos=` hard-coding — it freezes layout
   and defeats re-layout after edits (see `arch-layout-routing`).
3. **Group with `cluster_` subgraphs.** Subgraph names must start with
   `cluster` to render as frames; label them with the boundary they encode
   (zone, package group, region). Nesting is supported — mirror real
   containment only (see `arch-viewpoints`).
4. **Style semantically and sparingly**: `style=filled`, per-class attributes
   set via node/edge defaults (`node [shape=box]`), dashed for assumptions
   (`style=dashed` + label). Every visual distinction needs a legend note —
   DOT has no legend primitive, so add a legend subgraph or caption (see
   `arch-visual-conventions`).
5. **Render**: `dot -Tsvg in.dot -o out.svg` (also `-Tpng`, `-Tpdf`; engine
   binary selects layout: `neato -Tsvg`). Graphviz is free/open-source; pin
   the version — edge-routing changed across 2.x/3.x/12.x (see
   `arch-reproducible-rendering`).
6. **Tame large graphs**: `splines=ortho` for architecture-style right angles
   (slow on big graphs), `nodesep`/`ranksep` for breathing room, and split
   beyond ~60 nodes (see `arch-large-diagrams`).
7. **Verify**: `dot -Tcanon in.dot > /dev/null` parses; output exists and is
   nonempty; re-render is stable across runs (no random force-layout drift —
   `neato`/`fdp` need `from=` or fixed seeds to be reproducible).

## Engine quick reference

| Engine | Best for | Reproducibility note |
|---|---|---|
| `dot` | DAGs, dependency graphs | deterministic |
| `neato` | networks, meshes | use `from=file` to converge |
| `fdp` | large force layouts | seed-dependent |
| `twopi` | hub-and-spoke | deterministic |
| `sfdp` | very large graphs | seed-dependent |

## Rules
- Never pick the engine after drawing; engine choice changes the whole
  layout strategy (step 1).
- Never encode meaning that DOT cannot show (multiplicity, UML arrow kinds)
  and call it UML — route semantics to the notation skill (see
  `arch-validate-notation-semantics`).
- Never hand-place coordinates in maintained sources (step 2).
- Never ship force-layout output as reproducible without convergence input
  (engine table).

## Done when
- Engine is chosen deliberately and recorded in the source header.
- Clusters mirror real boundaries; styling distinctions are legended.
- Output parses via `-Tcanon` and renders nonempty with the pinned version.
- Re-renders are stable run-to-run.
