---
name: arch-package-diagrams
description: Use when showing namespaces, packages, modules, imports, and dependency direction. Covers cycle detection and coupling analysis. Not for DOT layout mechanics (see arch-graphviz), C4 component decomposition (see arch-c4-component-views).
---

# Create Package and Dependency Diagrams

## Scope
In: a codebase or design whose module structure (packages, namespaces,
modules) and import relationships must be shown.
Out (see other skills): layout engine tuning and huge graphs →
`arch-graphviz`; C4 component semantics → `arch-c4-component-views`; class
relationships inside a module → `arch-class-diagrams`.

## Workflow
1. **Derive packages from the actual structure.** Directory tree, namespace
   declarations, or build targets — copy names exactly (see
  `arch-evidence-model`). Invented package names make the diagram fiction.
2. **Derive edges from real imports.** Parse imports/includes per package and
   aggregate to package level. One arrow per dependency direction; collapse
   parallel imports, never guess an edge (see `arch-generate-from-inputs` for
   automated extraction).
3. **Choose direction semantics and state it.** Arrow = "imports" (compile
   time) vs "calls at runtime" — package diagrams show compile-time imports by
   default; if runtime edges are added, style them differently and legend it
   (see `arch-visual-conventions`).
4. **Hunt cycles.** Run a cycle check on the edge set (import linters, `madge`,
   `tsc --traceResolution`, `go mod` tools, `cargo deps`, or a topological
   sort). Every cycle is drawn in a distinct style and listed in the notes —
   cycles are findings, not layout problems.
5. **Measure coupling where it informs the decision.** Fan-in (how many import
   you) and fan-out (how many you import) flag unstable packages; annotate the
   outliers, do not decorate every node.
6. **Verify**: re-render after any restructure; a package diagram older than
   the last refactor is stale evidence (see `arch-current-future-state`).

## Reading the result

| Pattern | Meaning | Typical action |
|---|---|---|
| cycle A ⇄ B | mutual dependency | extract shared package or invert with interface |
| high fan-in + high fan-out | god package | split along responsibility |
| high fan-out, zero fan-in | unstable policy layer | depend on abstractions |
| orphan package | dead or not yet wired | confirm and remove or connect |

## Failure modes
- **Test imports leak in:** test-only imports make production packages look coupled. Exclude test trees by default and show them in a separate view if they matter.
- **Name-similarity edges:** `utils` in two packages is not a dependency. Only a resolved import creates an edge.
- **Re-export hiding:** a package imports another only through its `__init__` re-export. The edge still exists, so trace through re-exports rather than dropping it.
- **Stale diagram:** the diagram predates a refactor and shows a cycle that no longer exists, or misses a new one. Regenerate from the current tree.

## Rules
- Never draw an edge you did not derive from imports, code, or stated design
  intent; label intent-only edges as proposed (see `arch-evidence-model`).
- Never hide a cycle by reversing an arrow for prettier layout; cycles stay
  visible (see `arch-layout-routing` for honest layout).
- Never mix granularity: a diagram with `src/` next to `src/util/string/`
  needs a level decision (see `arch-viewpoints`).
- Never present this as runtime behavior; call graphs are a different view
  (see `arch-graphviz`, `arch-sequence-diagrams`).

## Done when
- Every package name matches the repository exactly.
- Every edge traces to a concrete import (or is labeled proposed).
- All cycles are styled distinctly and enumerated in notes.
- Fan-in/out outliers relevant to the question are annotated.
