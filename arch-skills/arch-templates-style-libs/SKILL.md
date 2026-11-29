---
name: arch-templates-style-libs
description: Use when packaging reusable diagram templates and style libraries. Covers conventions, examples, and renderer compatibility notes for free/open-source renderers. Not for defining the conventions themselves (see arch-visual-conventions), asset license review (see arch-asset-licensing).
---

# Build Templates and Style Libraries

## Scope
In: packaging a team's diagram conventions into reusable templates and
style libraries across the chosen free/open-source renderers.
Out (see other skills): defining what the conventions mean →
`arch-visual-conventions`; licensing bundled assets →
`arch-asset-licensing`; per-tool syntax → `arch-mermaid-flowcharts`,
`arch-mermaid-design-diagrams`, `arch-plantuml`, `arch-d2`, `arch-graphviz`,
`arch-umlet-authoring`, or `arch-diagrams-net`.

## Workflow
1. **Harvest before authoring.** Collect the three best existing diagrams per
   kind (context, container, sequence, deployment…) from real projects;
   templates written from imagination rot. Strip project specifics, keep
   structure, and mark placeholders (`<service-name>`) (see
   `arch-acceptance-criteria` for the checklist a template should pre-fill).
2. **Package per renderer, from one convention source.** The meaning table
   lives once (see `arch-visual-conventions`); each renderer gets its
   encoding: Mermaid `classDef` include file, PlantUML `skinparam`/stereotype
   include (vendored, see `arch-c4-plantuml` pattern), D2 `classes:` +
   shape defaults, Graphviz default-attribute prologue, UMLet palette XML
   (see `arch-umlet-authoring`), diagrams.net template `.drawio` (see
   `arch-diagrams-net`).
3. **Ship a worked example per template.** Every template file renders
   out-of-the-box with a filled example (not an empty frame): copy → rename
   → replace content. The example doubles as the template's render test.
4. **Record renderer compatibility notes per template**: minimum renderer
   version, required vendored includes, fonts assumed, formats verified
   (see `arch-reproducible-rendering`, `arch-export-formats`). A template
   that only renders on its author's machine is folklore, not a library.
5. **Version the library** in the repo (semver tag or dated CHANGELOG) and
   announce breaking style changes — templates drift silently otherwise,
   and old diagrams re-render differently after a style bump (see
   `arch-diagram-source-control`).
6. **Keep assets licensed.** Icons, fonts, or stencils bundled with the
   library carry their provenance file (see `arch-asset-licensing`); the
   free/open-source-only rule applies to library contents (see
   `arch-tooling-selection`).
7. **Verify**: CI renders every template example with the pinned stack (see
   `arch-render-automation`); a fresh session can produce a compliant
   diagram from the template alone — if they must ask "what color is
   external?", the template failed.

## Library layout sketch

```text
diagram-templates/
  mermaid/   style.mmd        flowchart.mmd (example)  README.md
  plantuml/  style.puml       c4-container.puml        README.md
  d2/        style.d2         topology.d2              README.md
  umlet/     team.uxf palette README.md
  LICENSES.md  (icons/fonts provenance)
```

## Rules
- Never fork the meaning table per renderer; one source, many encodings
  (step 2).
- Never ship a template without a rendering example and compatibility notes
  (steps 3–4).
- Never bump styles without a version note and re-render of dependents
  (step 5).
- Never bundle unlicensed assets into the library (step 6).

## Done when
- Each diagram kind has a template + worked example that renders in CI.
- Renderer compatibility notes are written per template.
- The library is versioned and its assets' licenses are recorded.
- A fresh session produces a compliant diagram from a template unaided.
