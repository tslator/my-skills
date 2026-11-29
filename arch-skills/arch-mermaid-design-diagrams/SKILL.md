---
name: arch-mermaid-design-diagrams
description: Use when writing Mermaid source for sequence, class, state, or ER diagrams. Covers syntax supported by the pinned Mermaid version and the intended Markdown host. Not for the diagram kind's semantics (see arch-sequence-diagrams, arch-class-diagrams, arch-state-machine-diagrams, arch-er-diagrams), Mermaid architecture views (see arch-mermaid-architecture).
---

# Author Mermaid Design Diagrams

## Scope
In: a sequence, class, state, or ER diagram to express in Mermaid syntax at a
pinned version. For UML-family views Mermaid is the **fallback** when
PlantUML is unavailable — PlantUML is the primary tool (see
`arch-tooling-selection`); use this skill when the fallback applies or when
the host renders Mermaid natively and the view stays inside Mermaid's UML
subset (sequence, class, state, ER).
Out (see other skills): what the arrows, multiplicities, and states *mean* →
`arch-sequence-diagrams`, `arch-class-diagrams`, `arch-state-machine-diagrams`,
`arch-er-diagrams`; kinds Mermaid cannot express (component, deployment, use
case, composite structure) → `arch-plantuml`; flowcharts →
`arch-mermaid-flowcharts`; rendering setup → `arch-mermaid-rendering`; host
quirks → `arch-mermaid-host-compatibility`.

## Workflow
1. **Check the pinned version supports the construct.** Mermaid's diagram types
   gain features between minors (e.g., sequence `box` grouping, class diagram
   annotations). Write the version into the source header before writing syntax.
2. **Pick the diagram type by semantics**, not familiarity: interactions over
   time → `sequenceDiagram`; static structure → `classDiagram`; lifecycle →
   `stateDiagram-v2`; data shape → `erDiagram`.
3. **Use the notation's full vocabulary where the host supports it**: sequence
   `alt`/`loop`/`par` fragments and `activate`; class visibility markers
   (`-`, `+`, `#`) and multiplicities `1..*`; state `state ... { }` nesting and
   `-->` choice points; ER `||--o{` crow's-foot cardinality.
4. **Keep source diff-friendly**: one diagram per file, one statement per line,
   participants declared in reading order, relationships sorted.
5. **Verify**: render locally with the pinned version, then preview on the
   target Markdown host — both must parse (see `arch-mermaid-host-compatibility`).

## Type quick reference

```text
sequenceDiagram            classDiagram                    stateDiagram-v2
  participant A               class Order {                 [*] --> Pending
  A->>B: request                -id: string                 Pending --> Paid : pay
  activate B                    +pay(amount)                Paid --> [*]
  alt ok                        Order }o--* Line
    B-->>A: reply
  else error
    B--xA: fault
  end
                           erDiagram
  async: A-)B  reply: -->>   ORDERS ||--o{ LINES : contains
```

## Version and host discipline

- Pin: `npx -p @mermaid-js/mermaid-cli@<x.y.z> mmdc ...` and record the version
  in the file header (see `arch-reproducible-rendering`).
- GitHub renders a specific bundled Mermaid; a feature working locally does not
  prove the host supports it. Test both before shipping (see
  `arch-mermaid-host-compatibility`).
- When the host lags the local version, downgrade the source to the host's
  feature set — the host is the constraint, not the local renderer.

## Rules
- Never use a construct the pinned version or target host cannot parse; choose
  a simpler notation and say what was omitted.
- Never fake a missing diagram type with a flowchart (e.g., hand-drawn
  "lifelines"); if Mermaid cannot express it, route to `arch-plantuml`.
- Never mix diagram types in one file; one `sequenceDiagram` header per file.
- Never let labels contain unescaped parentheses, quotes, or `#` — wrap in
  `"` quotes when in doubt (see `arch-mermaid-host-compatibility`).

## Done when
- The source parses and renders with the pinned version and on the target host.
- Every construct used exists in the pinned version's supported syntax.
- Participants/classes/states are declared in reading order, one statement per
  line.
- The file header records the pinned version and target host.
