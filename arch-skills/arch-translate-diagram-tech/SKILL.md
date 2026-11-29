---
name: arch-translate-diagram-tech
description: Use when moving a diagram between Mermaid, PlantUML, UMLet, Graphviz, D2, or visual editors. Covers concept mapping, documenting unsupported constructs, keeping stable element identities independent of layout where practical, and never promising lossless round trips. Not for per-tool syntax details (see arch-mermaid-design-diagrams, arch-plantuml, arch-umlet-authoring, arch-graphviz, arch-d2, arch-diagrams-net), model extraction (see arch-evidence-model).
---

# Translate Between Diagram Technologies

## Scope
In: an existing diagram that must move toolchains — Mermaid ↔ PlantUML ↔
D2 ↔ Graphviz ↔ UMLet ↔ diagrams.net/Excalidraw — including the folded-in
concern of keeping the architecture model separate from its presentation.
Out (see other skills): each tool's syntax and rendering →
`arch-mermaid-design-diagrams`, `arch-plantuml`, `arch-umlet-authoring`,
`arch-graphviz`, `arch-d2`, or `arch-diagrams-net`; extracting the underlying
model from inputs → `arch-evidence-model`.

## Workflow
1. **Extract the semantic model first; leave the layout behind.** From the
   source diagram, list elements (name, kind, boundary), relationships
   (source, target, kind, label), and annotations (assumption/proposed marks,
   legend entries). Layout, coordinates, and styling are presentation and
   are expected to be lost (this separation is the point of the skill).
2. **Map concepts to the target's vocabulary** — same meaning, target
   idiom:

   | Source concept | Mermaid | PlantUML | D2 | Graphviz |
   |---|---|---|---|---|
   | boundary/group | subgraph | rectangle/Boundary | container | cluster |
   | store | `[( )]` | database | `shape: database` | cylinder |
   | dashed/assumption | `-.->` | `-[dashed]->` | stroke-dash | style=dashed |
   | sequence fragment | alt/loop | alt/loop | sequence | — (no native) |

3. **Inventory unsupported constructs honestly.** Graphviz has no sequence
   semantics; Mermaid lacks UML composite structure; a visual editor's
   hand-drawn stereotype cannot round-trip to text. Each gap gets a row:
   `construct | lost or approximated | approximation + legend note`. Never
   fake a construct the target cannot express (see `arch-composite-and-object-diagrams`
   approximation rule).
4. **Keep element identities stable across the move.** Node ids/names carry
   over verbatim where the target's syntax allows — they are what
   `arch-validate-cross-view` and git history depend on; renaming during
   translation is a separate, recorded decision.
5. **Never promise lossless round trips.** State the direction's losses
   before starting (text→visual loses style precision; visual→text loses
   freeform layout and custom drawing). Translation is a migration with a
   changelog, not a copy (see `arch-acceptance-criteria` for agreeing the
   acceptable losses up front).
6. **Re-render and re-review in the target.** The translated diagram passes
   the normal gates — render (see `arch-validate-syntax-rendering`), legend
   completeness, and semantic diff against the extracted model from step 1:
   same elements, same relationships, documented losses only.
7. **Archive the source form** if it was the reviewed artifact (see
   `arch-diagram-source-control`); future readers may need to know what was
   lost.

## Loss inventory template

| Construct in source | Target status | Action |
|---|---|---|
| UML composition diamond | Mermaid: none | association + label, legend |
| swimlanes | Graphviz: none | cluster per lane + note |
| hand-drawn icon set | text tools: none | built-in shape + label |

## Rules
- Never translate layout-by-coordinate into a text tool expecting fidelity
  (step 1).
- Never silently drop a construct; every loss is inventoried (steps 3, 5).
- Never rename elements during translation (step 4).
- Never ship the translation before the semantic diff is clean (step 6).

## Done when
- The semantic model is extracted and the target re-renders matching it.
- The loss inventory is complete and each approximation is legended.
- Element identities match the source where syntax allowed.
- Both forms (or the archived source) are versioned.
