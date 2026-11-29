---
name: arch-reproducible-rendering
description: Use when renderer output must be stable across machines and time. Covers pinning renderer versions, runtime dependencies, layout engines, fonts, and templates with documented installation using free/open-source components only. Not for network isolation (see arch-offline-rendering), per-tool invocation (see arch-mermaid-rendering, arch-plantuml, arch-graphviz, arch-d2, arch-umlet-rendering).
---

# Build Reproducible Rendering Environments

## Scope
In: the environment contract that makes `render(diagram)` produce the same
pixels on every machine and next year — versions, dependencies, fonts,
templates.
Out (see other skills): cutting network access and vendoring for air gaps →
`arch-offline-rendering`; invoking a specific tool → `arch-mermaid-rendering`,
`arch-plantuml`, `arch-graphviz`, `arch-d2`, or `arch-umlet-rendering`;
CI wiring → `arch-render-automation`.

## Workflow
1. **Inventory every renderer the project uses** (Mermaid CLI, PlantUML jar,
   Graphviz, D2, Kroki images, UMLet) and **pin each to an exact version** —
   semver ranges are unpinned. Record pins in one machine-readable place:
   a lockfile, `render.lock`/`package.json`, compose image tags, or a
   versions table in the docs build (see `arch-render-automation`).
2. **Pin the transitive stack, not just the headline tool**: PlantUML needs
   its JRE and Graphviz; Mermaid CLI needs its Chromium; D2 needs its layout
   engine. A pinned jar on drifting Java still drifts (see `arch-plantuml`,
   `arch-mermaid-rendering` for per-tool stacks).
3. **Pin fonts.** Text metrics change layout: declare the font family,
   install it in the render environment (container base image or `fc-cache`
   step), and verify no fallback occurs — missing glyphs render as boxes and
   wrapped labels move boxes (see `arch-render-diagnostics`).
4. **Vendor templates and style includes** (C4 macros, theme `.puml`,
   classDef blocks) at pinned revisions so styling does not change under
   existing sources (see `arch-c4-plantuml`, `arch-templates-style-libs`).
5. **Containerize the render environment** where possible: one image with
   all pinned renderers is the strongest pin; document installation from
   free/open-source components only — no proprietary renderers or paid
   engines (see `arch-tooling-selection` filter).
6. **Record the environment beside the output**: render headers or a
   generated `RENDER-INFO` file (tool, version, font set, date) make any
   artifact traceable to its environment (see `arch-diagram-source-control`).
7. **Verify**: render a golden diagram in two environments (local + CI);
   outputs should match structurally (SVG diff on text/positions, or pixel
   diff with tolerance); any mismatch is an unpinned dependency found — fix
   the pin, not the tolerance (see `arch-render-automation`).

## Pin manifest template

| Component | Pinned version | Where pinned |
|---|---|---|
| mermaid-cli | 11.4.2 | package.json |
| Chromium (puppeteer) | bundled w/ above | lockfile |
| plantuml | 1.2024.8 | vendor/plantuml.jar |
| graphviz | 12.1 | Dockerfile |
| d2 | 0.6.6 | Dockerfile |
| font: Inter | 4.0 | Dockerfile + fc-list check |

## Rules
- Never pin a tool but leave its runtime (JRE, Chromium, fonts) unpinned
  (step 2–3).
- Never introduce a proprietary renderer or engine into the environment
  (step 5).
- Never let "works on my machine" close a golden-render mismatch (step 7).
- Never bump a renderer casually mid-project; a bump is a change with a
  re-render of every affected diagram (see `arch-diagram-source-control`).

## Done when
- Every renderer, runtime, layout engine, font, and template has an exact
  pin in a recorded manifest.
- Installation is scripted from free/open-source components only.
- Golden-diagram renders match across two environments.
- Artifacts carry (or can be traced to) their render-environment record.
