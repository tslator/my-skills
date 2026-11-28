---
name: arch-tooling-selection
description: Use when choosing a diagram notation or tool, or when the free/open-source-only constraint must be applied. Covers matching semantics, editing, automation, and output requirements to free/open-source tools and excluding proprietary free tiers, trials, and paid-only extensions. Not for operating a chosen tool (see the matching tool skill), per-asset license auditing (see arch-asset-licensing).
---

# Select Notation and Free/Open-Source Tooling

## Scope
In: the purpose brief, viewpoint set, and delivery constraints; the output is a
notation plus tool per diagram, with a stated reason.
Out (see other skills): using the chosen tool → the matching tool skill
(`arch-mermaid-flowcharts`, `arch-plantuml`, `arch-graphviz`, `arch-d2`,
`arch-diagrams-net`, `arch-excalidraw`, `arch-archimate-archi`,
`arch-umlet-authoring`); license auditing of added assets →
`arch-asset-licensing`; renderer environment build-out →
`arch-reproducible-rendering`.

## Workflow
1. **Collect requirements** from the brief: required notation semantics (UML
   stereotypes, C4 levels, ER crow's foot), editing mode (text source vs visual
   editor), automation needs (CI rendering, regeneration), output formats, and
   the target host's renderer (GitHub, GitLab, static site, print).
2. **Shortlist by semantics first, tool second.** Pick the notation that states
   the meaning (see `arch-viewpoints`), then the tools that support it. If no
   free tool supports a required construct (e.g., UML composite structure),
   record the gap rather than approximating silently.
3. **Apply the free/open-source filter.** A tool qualifies only if the client,
   its required layout engines, and any extensions needed for this job are
   free/open-source. Proprietary products, "free tier" hosted editors, trials,
   and paid-only plugins are excluded even when the core is open.
4. **Prefer the environment default.** When several tools fit, prefer the one
   already installed or renderable in the target host; a Mermaid view that
   renders on the host beats a PlantUML view that needs a server nobody runs.
5. **Record the decision** per diagram: notation, tool, version to pin, and the
   reason. This line belongs in the diagram's source header.
6. **Verify**: render one representative diagram with the chosen tool at the
   pinned version before committing to the set (see `arch-validate-syntax-rendering`).

## Selection table

| Requirement | Default choice | Alternative |
|---|---|---|
| Markdown-hosted architecture views | `arch-mermaid-flowcharts` / `arch-mermaid-architecture` | `arch-d2` |
| Full UML (class, sequence, state, composite) | `arch-plantuml` | `arch-mermaid-design-diagrams` (subset) |
| C4 views with consistent styling | `arch-c4-plantuml` | `arch-mermaid-architecture` |
| Large dependency graphs, auto-layout | `arch-graphviz` | `arch-d2` |
| Pixel-precise visual editing, stencils | `arch-diagrams-net` | `arch-archimate-archi` |
| Throwaway exploratory sketch | `arch-excalidraw` | `arch-umlet-authoring` |
| Multi-language gateway rendering | `arch-kroki-renderer` | per-tool CLIs |

## Rules
- Never recommend a proprietary tool, a hosted free tier, or a paid extension,
  even as a convenience note; state the limitation instead.
- Never choose a tool the target host cannot render without saying so in the
  decision record.
- Never mix two tools for one diagram set without a stated reason (round-trip
  loss is documented in `arch-translate-diagram-tech`).
- Version pinning is part of the decision, not a later step (see
  `arch-reproducible-rendering`).

## Done when
- Every diagram has a notation + tool + pinned version with a one-line reason.
- The free/open-source filter is explicitly applied and recorded per tool.
- Notation gaps the chosen tools cannot express are listed as gaps, not faked.
- A sample diagram renders successfully with the chosen stack.
