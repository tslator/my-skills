---
name: arch-diagrams-net
description: Use when precise visual editing in diagrams.net or draw.io is the right tool choice. Covers editable native source, export readability checks, and stencil provenance. Not for text-based source tools (see arch-mermaid-flowcharts, arch-plantuml, arch-d2), stencil license checks (see arch-asset-licensing).
---

# Author and Export diagrams.net Diagrams

## Scope
In: diagrams where pixel-level visual control justifies a visual editor —
stakeholder topology, hybrid diagrams with custom layout — edited in the
open-source diagrams.net / draw.io editor.
Out (see other skills): text-source tools and when to prefer them →
`arch-tooling-selection`, `arch-mermaid-flowcharts`, `arch-d2`; stencil/icon
license auditing → `arch-asset-licensing`; notation semantic validation →
`arch-validate-notation-semantics`.

## Workflow
1. **Keep the native `.drawio` (or `.xml`) file as the source of truth.**
   The editor also embeds its XML inside PNG/SVG/PDF exports — those count
   as *exports with source*, but the plain `.drawio` file diffs and merges
   better in git; commit it and treat rendered formats as build products
   (see `arch-diagram-source-control`).
2. **Prefer uncompressed or `--format xml` saves for version control**; the
   compressed binary-in-XML encoding diffs terribly. One diagram per file;
   multi-page files only when pages share a story (see `arch-large-diagrams`).
3. **Use stencils with provenance.** Built-in shapes are fine; third-party
   stencil packs and icon sets vary in license — record the pack name,
   source, and license beside the diagram set (see `arch-asset-licensing`).
   Avoid cloud-provider icon packs with restricted terms (see
   `arch-cloud-topology-views` symbol strategy).
4. **Encode meaning in style discipline**: the editor enforces no notation,
   so define a style sheet for the set (shape per element kind, line style
   per relation kind, colors) and apply it via the editor's style copy/paste
   or a shared template `.drawio` (see `arch-templates-style-libs`,
   `arch-visual-conventions`).
5. **Connect, don't float.** Use glue points so edges stay attached when
   boxes move; a floating edge is a future lie (same principle as
   `arch-umlet-authoring`).
6. **Export deliberately**: desktop CLI (`drawio -x -f svg -o out.svg in.drawio`)
   or editor export; then **verify readability at target size** — open the
   export at the size the document will show it; text below legibility means
   split or simplify (see `arch-accessible-diagrams`, `arch-export-formats`).
7. **Verify**: `.drawio` opens cleanly in a fresh editor session with no
   missing stencil warnings; exports match the editor view (font fallback
   differences are the usual drift); every custom style is covered by the
   legend.

## Rules
- Never keep only PNGs: the editable `.drawio` is the deliverable (step 1).
- Never add stencil packs without a recorded license (see
  `arch-asset-licensing`).
- Never claim UML or C4 compliance from a visual editor; notation review is
  separate (see `arch-validate-notation-semantics`).
- Never let the editor's auto-layout churn re-route every edge in a diff —
  lock positions once reviewed (see `arch-diagram-source-control`).

## Done when
- The `.drawio` source is committed, uncompressed, and reopens without
  missing-stencil warnings.
- All edges are glued; style matches the set's style sheet.
- Exports verified legible at target display size.
- Stencil/icon provenance is recorded for every non-builtin asset.
