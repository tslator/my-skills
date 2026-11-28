---
name: arch-accessible-diagrams
description: Use when diagrams must be readable by all audiences or published externally. Covers readable typography, sufficient contrast, non-color-only distinctions, descriptive captions, and text alternatives per medium. Not for export format selection (see arch-export-formats), convention definition (see arch-visual-conventions).
---

# Design Accessible Diagrams

## Scope
In: making diagrams usable by the widest audience — color-blind readers,
low vision, screen-reader users, people on small screens or projectors.
Out (see other skills): choosing SVG/PNG/PDF → `arch-export-formats`;
defining what marks mean → `arch-visual-conventions`; embedding into docs →
`arch-diagram-docs-integration`.

## Workflow
1. **Typography floor.** At final display size, labels must hit a minimum
   effective size (≥ ~12px on web, larger for projection); prefer ≥14px in
   source so downscales survive. Test by rendering at the smallest target
   width, not on the author's monitor (see `arch-export-formats` scale).
2. **Contrast check.** Text and shape strokes against the background meet
   WCAG-style contrast (≥ 4.5:1 for text, ≥ 3:1 for meaningful graphics);
   check both light and dark viewers if the host supports both (see
   `arch-mermaid-host-compatibility` for dark-mode render drift).
3. **Never color-only.** Every color-coded meaning gets a second channel —
   shape, line style, icon, or text label (external = dashed border, not
   just gray). Verify with a grayscale print or color-blindness simulator:
   the diagram must still answer its question (see `arch-visual-conventions`
   channel table).
4. **Structure aids parsing**: consistent reading direction, numbered
   sequences for flows, and short labels — dense label text in tiny boxes is
   the most common accessibility failure (see `arch-layout-routing`).
5. **Text alternatives per medium:**
   - *Markdown/docs*: alt text on the image plus a real caption naming the
     viewpoint; for key diagrams, a short textual summary or the source
     block below (screen readers get the structure);
   - *SVG*: `<title>`/`aria-label` and real text elements (not rasterized
     text) where the tool allows (see `arch-export-formats`);
   - *slides/chat*: spoken or written walkthrough — the diagram supports it,
     it does not replace it.
6. **Captions carry the takeaway.** Caption = viewpoint + one-line finding
   ("Container view — all writes flow through the Orders API"), so the
   diagram's conclusion survives being quoted without the image (see
   `arch-diagram-docs-integration`).
7. **Verify**: grayscale render still decodes; contrast measured, not
   eyeballed; alt text + caption present for every shipped diagram; smallest
   target rendering legible.

## Accessibility checklist

| Check | Pass bar |
|---|---|
| min effective font size | ≥12px at smallest target |
| text contrast | ≥ 4.5:1 |
| graphic contrast | ≥ 3:1 |
| color-only coding | none (second channel present) |
| alt text + caption | every shipped diagram |
| dark/light viewer check | both render correctly |

## Rules
- Never ship a diagram whose legend distinguishes by color alone (step 3).
- Never ship without alt text and a takeaway caption (steps 5–6).
- Never judge legibility on the author's display (step 1).
- Never let accessibility fixes change meaning; second channels only (see
  `arch-visual-conventions`).

## Done when
- Contrast and size measured at target sizes, both themes.
- Every color distinction has a non-color twin.
- Alt text, caption, and (for key diagrams) textual summary shipped.
- Grayscale test passes.
