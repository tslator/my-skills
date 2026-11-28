---
name: arch-component-interface-diagrams
description: Use when modeling UML components with provided and required interfaces, ports, and connectors. Covers component notation supported by the selected UML tool. Not for C4 component views (see arch-c4-component-views), internal part structure (see arch-composite-and-object-diagrams).
---

# Create Component and Interface Diagrams

## Scope
In: software components whose contracts (provided/required interfaces, ports,
connectors) must be shown in UML component notation.
Out (see other skills): C4-style component decomposition →
`arch-c4-component-views`; internal part/connector wiring of one classifier →
`arch-composite-and-object-diagrams`; notation syntax in tools →
`arch-plantuml`, `arch-mermaid-design-diagrams`.

## Workflow
1. **Define each component as a replaceable unit with contracts.** A UML
   component is a modular deployable/logical unit ("Payment Gateway",
   "Tax Calculator") exposing interfaces. If the unit is a deployable in the
   C4 sense, use `arch-c4-container-views` instead.
2. **Draw provided interfaces as lollipops (ball sockets), required as
   sockets (half-cups)** on the component border, each labeled with the
   interface name. When the tool lacks lollipop notation, use labeled
   dependency arrows (`providedInterface` / `requiredInterface` stereotypes)
   and legend the substitution (see `arch-plantuml` for support).
3. **Wire components with connectors** — assembly contexts joining one provided
   and one required interface. Every connector must resolve: a required
   interface with no provider is a gap; draw it dangling and label it.
4. **Model ports when interaction points matter.** A port is a typed
   interaction point distinct from the component's classifier; use ports when
   the same component can be wired differently in different assemblies (deep
   internal wiring is `arch-composite-and-object-diagrams`).
5. **State the abstraction level.** Component diagrams sit between C4
   containers and classes; declare whether components here are deployables,
   libraries, or logical groupings (see `arch-viewpoints`).
6. **Verify**: every required interface has a provider or a gap label; every
   interface name appears in code or the design glossary (see
   `arch-evidence-model`).

## Notation support matrix

| Construct | Typical support |
|---|---|
| component box `<<component>>` | broad (Mermaid classDiagram approximates) |
| lollipop/socket interfaces | PlantUML, UMLet, diagrams.net; not core Mermaid |
| ports `::` on border | PlantUML composite support, UMLet manual |
| assembly connectors | UMLet, diagrams.net; PlantUML via composite |

Check the matrix before promising notation; approximate only with an explicit
legend (see `arch-composite-and-object-diagrams` rule on silent approximation).

## Rules
- Never use a plain dependency arrow where a provided/required pair carries
  the meaning; if notation is missing, stereotype the arrow and legend it.
- Never leave a required interface silently unconnected; gaps are findings.
- Never mix C4 component names and UML component names in one diagram without
  a naming convention note (see `arch-validate-cross-view`).
- Never draw internal parts and connectors here; that is a composite structure
  view (see `arch-composite-and-object-diagrams`).

## Done when
- Every component has its provided and required interfaces drawn and named.
- Every required interface is connected or explicitly marked as a gap.
- The abstraction level of "component" is stated in the caption.
- Notation substitutions are documented in the legend.
