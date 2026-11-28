---
name: arch-mermaid-architecture
description: Use when writing Mermaid architecture or C4 syntax views. Covers checking version support and stability first and falling back to clearly labeled flowchart-based views for portability. Not for C4 view semantics (see arch-c4-container-views), host rendering quirks (see arch-mermaid-host-compatibility).
---

# Author Mermaid Architecture Views

## Scope
In: an architecture view (deployment-style `architecture-beta` or the C4
helpers) to express in Mermaid.
Out (see other skills): what belongs in a C4 container/component view →
`arch-c4-container-views`, `arch-c4-component-views`; flowchart authoring
mechanics → `arch-mermaid-flowcharts`; C4-PlantUML as the stable alternative →
`arch-c4-plantuml`; host parse failures → `arch-mermaid-host-compatibility`.

## Workflow
1. **Check support before writing.** `architecture-beta` and Mermaid's C4
   support are newer and move between minor versions; many documentation hosts
   render an older bundled Mermaid. Verify the construct parses with the pinned
   version *and* on the target host before investing in the layout.
2. **Decide native vs. flowchart fallback.** Use native syntax only when both
   local renderer and host support it and the diagram will live there long.
   Otherwise build the view as a labeled flowchart (see `arch-mermaid-flowcharts`)
   and state the convention in the caption: "flowchart-based container view".
3. **For `architecture-beta`**: declare `group` boundaries first (they encode
   the deployment zones), then `node`s inside groups, then `junction`s and
   `link`s. Direction words (`T`,`B`,`L`,`R`) control placement, not meaning —
   meaning lives in link labels.
4. **For Mermaid C4**: use `C4_Container`/`C4_Component` with `System_Boundary`
   and `Container_Boundary`; keep element names identical to the rest of the
   view set (see `arch-validate-cross-view`).
5. **Keep semantics with the notation skill.** Element selection, boundary
   rules, and the C4-container-vs-OS-container distinction are owned by
   `arch-c4-container-views`; this skill only maps them to Mermaid syntax.
6. **Verify**: render locally, preview on the host, and confirm every boundary
   and label survived — silent label truncation in native syntax is a known
   failure mode; truncation means fall back to the flowchart form.

## Fallback decision

| Condition | Choice |
|---|---|
| Pinned version + host both parse `architecture-beta` | native syntax |
| Host lags or diagram must survive host upgrades | labeled flowchart |
| C4 view must match a PlantUML sibling set | use `arch-c4-plantuml` instead |
| View needs constructs Mermaid lacks | route to `arch-plantuml` or `arch-d2` |

## Rules
- Never ship a native `architecture-beta` or C4 view without a successful parse
  on the target host; "renders on my machine" is not acceptance.
- Never mix native architecture syntax and flowchart elements in one diagram.
- Never let the fallback flowchart silently change meaning: same elements, same
  boundary names, same edge labels as the native form would carry.
- Never use C4 syntax to decide C4 semantics; the notation skill owns that
  (see `arch-c4-container-views`).

## Done when
- Version and host support for every construct used is verified and recorded in
  the source header.
- The view uses native syntax or states its flowchart convention in the caption.
- Element and boundary names match the shared identity list for the view set.
- The rendered output shows all labels untruncated on local renderer and host.
