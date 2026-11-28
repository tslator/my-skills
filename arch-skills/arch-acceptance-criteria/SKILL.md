---
name: arch-acceptance-criteria
description: Use when a diagram deliverable needs its done-criteria defined before authoring. Covers required elements, relationship meanings, source and render formats, target viewer, readability checks, and validation expectations. Not for executing the checks (see arch-validate-syntax-rendering, arch-validate-notation-semantics), lifecycle status tracking (see arch-current-future-state).
---

# Define Diagram Acceptance Criteria

## Scope
In: the purpose brief, viewpoint set, and tooling decision; the output is a
checkable acceptance list attached to the diagram deliverable.
Out (see other skills): running the render gate → `arch-validate-syntax-rendering`;
notation review → `arch-validate-notation-semantics`; cross-view reconciliation →
`arch-validate-cross-view`; ongoing lifecycle status → `arch-current-future-state`.

## Workflow
1. **List required elements.** Name every element the diagram must contain
   (from the evidence ledger rows assigned to this viewpoint, see
   `arch-evidence-model`). An element list is checkable; "shows the main
   services" is not.
2. **Define relationship meanings.** For each arrow type in the diagram, state
   what it means (calls, publishes to, depends on, contains) and confirm the
   notation skill supports that meaning — otherwise the arrow lies (see
   `arch-visual-conventions`).
3. **Fix source and render formats.** Source file path and format (e.g.,
   `.mmd`, `.puml`), render format (SVG/PNG/PDF, see `arch-export-formats`),
   and where the rendered artifact lives relative to the source.
4. **Fix the target viewer.** Where the diagram will be read (repo Markdown,
   docs site, slide, print) and the renderer that will display it there — this
   drives host compatibility checks (see `arch-mermaid-host-compatibility`).
5. **Write readability checks.** Concrete and checkable: minimum effective font
   size at target size, legend present for every non-default shape or color,
   no color-only distinctions (see `arch-accessible-diagrams`), caption names
   the abstraction level.
6. **Write validation expectations.** Which automated gates run (parse + render
   + nonempty output), which manual reviews run (notation semantics, evidence
   spot-checks), and what evidence of validation is kept.
7. **Verify**: every criterion is independently checkable by a fresh session
   without asking the author a question.

## Acceptance checklist template

```text
Diagram: <name>            Viewpoint/level: <...>
Source:   <path>.mmd       Render: <path>.svg (renderer + version)
Target:   <viewer>         Caption: <abstraction level stated>
Elements required: <list, from ledger>
Arrow meanings: <type> = <meaning>; legend covers all types used
Readability: min font <n>px at target, legend complete, no color-only coding
Validation: parse OK, render OK + nonempty, notation review by <who/when>,
            evidence spot-check on <rows>
Assumptions shown: <which ledger rows appear dashed/labeled>
```

## Rules
- Never author a diagram without a filled checklist; if the deliverable is a
  throwaway sketch, say so in one line and stop (see `arch-excalidraw`).
- Never leave a criterion that requires asking the author how to check it.
- Never accept "looks fine" as a readability result; use the concrete checks.
- If the requester cannot supply recovery objectives, SLAs, or element names,
  the criteria must say "not supplied" rather than invent them.

## Done when
- The checklist is filled for every diagram in the deliverable.
- Every criterion is mechanically or manually checkable without the author.
- Arrow meanings match what the chosen notation actually supports.
- The validation gates (automated and manual) are named with owners.
