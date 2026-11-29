---
name: arch-excalidraw
description: Use when an exploratory hand-drawn-style architecture sketch is needed in Excalidraw. Covers retaining editable source and labeling informal notation explicitly. Not for formal notation validation (see arch-validate-notation-semantics), precise topology (see arch-diagrams-net).
---

# Create Excalidraw Architecture Sketches

## Scope
In: exploratory, disposable-by-design architecture sketches — whiteboarding a
boundary question, comparing two designs, illustrating a talk — created in
the open-source Excalidraw editor.
Out (see other skills): formal notation validation → `arch-validate-notation-semantics`;
formal view authoring → `arch-diagram-workflow`; precise, maintained topology → `arch-diagrams-net`; text-
source reproducibility → `arch-mermaid-flowcharts`, `arch-d2`.

## Workflow
1. **Declare the sketch's status up front.** Every Excalidraw artifact starts
   with a title-block text element: `SKETCH — not authoritative`, plus date
   and author. The hand-drawn style already signals informality; the label
   makes it explicit for screenshots stripped of context (see
   `arch-review-assumptions`).
2. **Keep the editable source.** `.excalidraw` (JSON) or `.excalidraw.png`
   (PNG with embedded scene) are both editable; commit the file next to the
   document that uses it — a pasted PNG with no source is a dead sketch (see
   `arch-diagram-source-control`). Prefer `.excalidraw.png` when the file
   doubles as the shareable image on GitHub.
3. **Use the library discipline.** Shared shapes live in the scene or in a
   project `.excalidrawlib` library file; when a symbol recurs across
   sketches (service box, store cylinder), define it once and reuse (see
   `arch-templates-style-libs`). Custom meanings get an in-canvas legend —
   Excalidraw notation means whatever the legend says (see
   `arch-visual-conventions`).
4. **Constrain the informality honestly.** Sketches may omit arrows'
   direction discipline, multiplicities, and boundary semantics — say what
   is omitted in a corner note ("arrows show adjacency, not call direction").
   Silent omission is how sketches get cited as specs.
5. **Promote deliberately.** When a sketch survives review, rebuild it in
   the chosen formal tool rather than "fixing" it in place — the sketch
   feeds `arch-evidence-model` and the notation skill rebuilds (see
   `arch-translate-diagram-tech` for concept mapping).
6. **Export for the medium**: PNG/SVG export with or without background;
   check legibility at target size (hand-drawn fonts shrink badly) (see
   `arch-accessible-diagrams`, `arch-export-formats`).
7. **Verify**: the scene file reopens with all elements; the status label and
   legend are inside the exported image, not just the canvas margins;
   nothing confidential is in a sketch sent to public Excalidraw instances
   (self-host or local file mode for confidential work, see
   `arch-offline-rendering`).

## Rules
- Never ship a sketch without its status label and omission note (steps 1,
  4).
- Never treat a sketch as current-state evidence; promotion means rebuild
  (step 5).
- Never paste Excalidraw images into docs without the saved scene file (see
  `arch-diagram-source-control`).
- Never send confidential architecture content to public instances (see
  `arch-offline-rendering`).

## Done when
- The exported image carries the SKETCH status label, date, author, and
  notation legend.
- The `.excalidraw`/`.excalidraw.png` source is stored beside its consumer.
- Omitted formal semantics are stated on-canvas.
- Surviving ideas are scheduled for formal rebuild, not cited as-is.
