---
name: arch-plantuml
description: Use when writing or rendering PlantUML source for UML diagrams. Covers local rendering dependencies, textual source retention, and include management. Not for diagram-kind semantics (see the matching notation skill), C4 macros (see arch-c4-plantuml), gateway hosting (see arch-kroki-renderer).
---

# Author and Render PlantUML Diagrams

## Scope
In: writing `.puml` source for UML diagram types (sequence, class, state,
activity, component, deployment, use case) and rendering it locally.
Out (see other skills): what the diagram kind means → the matching notation
skill (`arch-sequence-diagrams`, `arch-class-diagrams`, …); C4 macro library →
`arch-c4-plantuml`; shared rendering gateway → `arch-kroki-renderer`;
Mermaid alternatives → `arch-mermaid-design-diagrams`.

## Workflow
1. **Install the stack pinned.** PlantUML is a free/open-source Java jar:
   `plantuml.jar` plus a JRE. For full output support add **Graphviz**
   (`dot`) — required for class/component/use-case layouts; sequence, state,
   and activity v2 can run without it (ELK layout is bundled as an
   alternative: `!pragma layout smetana`). Record jar + JRE + Graphviz
   versions (see `arch-reproducible-rendering`).
2. **Keep textual source as the artifact.** One diagram per `.puml` file,
   filename = diagram name, `@startuml <name>` matching; rendered outputs
   are build products (see `arch-diagram-source-control`).
3. **Manage includes explicitly.** Shared styling and stereotype libraries
   go in `!include`d `.puml` files. For offline and reproducibility, vendor
   the includes locally and reference them by relative path — remote
   `!include` URLs silently break air-gapped builds and change output when
   upstream moves (see `arch-offline-rendering`).
4. **Write with the notation's vocabulary** (semantics owned by the notation
   skills): `@startuml` blocks per kind, `skinparam` for styling kept in the
   shared include, `title` always, `legend` when custom styling exists.
5. **Render locally**: `java -jar plantuml.jar -tsvg diagrams/*.puml`
   (also `-tpng`, `-tlatex`, `-thtml`); `-checkonly` for a fast parse gate in
   pre-commit; `-v` prints the version for the record.
6. **Layout control.** When automatic layout tangles, use `together`,
   `hidden` edges, `top-to-bottom`/`left-to-right` direction, or `newpage`
   for multi-page output — but never change meaning for prettiness (see
   `arch-layout-routing`).
7. **Verify**: parse-check passes, outputs exist and are nonempty, and the
   rendered diagram matches the notation the source claims (see
   `arch-validate-syntax-rendering`).

## Invocation reference

```bash
java -jar plantuml.jar -tsvg -o ../dist diagrams/*.puml   # render set
java -jar plantuml.jar -checkonly diagrams/*.puml          # parse gate
java -jar plantuml.jar -v                                  # version record
# Graphviz optional except for class/component/use-case layouts
```

## Rules
- Never use remote includes in committed source; vendor them (see
  `arch-offline-rendering`).
- Never present PlantUML output as UML-correct because it rendered; the tool
  is permissive — semantics are reviewed separately (see
  `arch-validate-notation-semantics`).
- Never leave versions unpinned in CI (see `arch-reproducible-rendering`).
- Never mix C4 macro syntax into plain `.puml` sets without the C4 include
  discipline (see `arch-c4-plantuml`).

## Done when
- Every diagram is a `.puml` file with matching `@startuml` name and title.
- Includes are vendored and referenced relatively.
- Render command, jar/JRE/Graphviz versions are recorded.
- Parse gate and render checks pass with nonempty outputs.
