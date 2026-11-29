---
name: arch-visual-conventions
description: Use when defining or applying shape, line, arrow, grouping, and legend conventions for a diagram set. Covers distinguishing data flow, control flow, dependency, and containment visually. Not for layout tuning (see arch-layout-routing), packaging conventions into templates (see arch-templates-style-libs).
---

# Apply Semantic Visual Conventions

## Scope
In: the visual grammar for a diagram set — what shapes, line styles, arrow
heads, grouping, and colors mean — defined once and applied everywhere.
Out (see other skills): reducing crossings and bends → `arch-layout-routing`;
packaging conventions as templates → `arch-templates-style-libs`; notation
notation-semantic validation → `arch-validate-notation-semantics`.

## Workflow
1. **Define the meaning classes the set must distinguish visually.** The
   classic four, which readers most often confuse:
   - *data flow* (data moves: `──▶` solid with payload labels);
   - *control flow* (execution triggers: `→` with sequence/condition);
   - *dependency* (compile/knowledge: `┄▶` dashed arrow);
   - *containment* (membership: nesting/frames, not arrows).
   If the set also shows ownership, assumption, or proposed status, give each
   a distinct visual channel too (line style, border, opacity — not color
   alone, see `arch-accessible-diagrams`).
2. **Assign one visual channel per meaning and freeze the table.** Example
   project table:

   | Meaning | Visual |
   |---|---|
   | sync call | solid arrow |
   | async/event | dashed arrow + `⇢` |
   | data flow | thick line + payload label |
   | dependency | thin dashed arrow |
   | containment | enclosing frame |
   | assumption | dashed border + `?` |
   | proposed | gray fill + `proposed` tag |

3. **Shape vocabulary: few, stable, documented.** Box = service/component,
   cylinder = store, frame = boundary, person = actor — follow the host
   notation when one applies (UML/C4 have their own shapes; do not fight
   them, see `arch-validate-notation-semantics`). Every shape used appears in
   the legend.
4. **Legends are mandatory, not decorative.** Every diagram carries (or its
   page carries) a legend covering every non-default mark actually used;
   a reader must never guess whether a dashed box is "assumption" or
   "external" (see `arch-validate-notation-semantics` legend audit).
5. **Consistency across the set beats local beauty.** When one diagram needs
   an exception, extend the table globally and re-legend the set — a private
   convention in one diagram poisons the set (see `arch-validate-cross-view`).
6. **Encode conventions in the tools**: classDef blocks (Mermaid), skinparam
   includes (PlantUML), classes (D2), palettes (UMLet) — so convention
   enforcement is mechanical, not vigilance (see `arch-templates-style-libs`).
7. **Verify**: take any two diagrams from the set, hide captions, and swap
   their legends — if either becomes misreadable, conventions diverged.

## Rules
- Never encode meaning in color alone (see `arch-accessible-diagrams`).
- Never reuse one visual mark for two meanings in the same set.
- Never let a diagram use a mark absent from the legend, or a legend entry
  unused by the diagram (see `arch-validate-notation-semantics`).
- Never change a convention silently; the table changes first, diagrams
  follow (step 5).

## Done when
- The meaning→visual table exists for the set and covers flow kinds,
  containment, assumption, and proposed status.
- Every diagram's legend matches its used marks exactly.
- Conventions are encoded in tool style files, not hand-applied ad hoc.
- The legend-swap test passes across the set.
