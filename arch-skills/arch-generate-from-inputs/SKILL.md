---
name: arch-generate-from-inputs
description: Use when generating diagrams from supplied schema definitions, dependency metadata, deployment manifests, or source analysis. Covers retaining provenance and distinguishing static dependencies from runtime interactions. Not for hand-authored view orchestration (see arch-diagram-workflow), schema-specific table views (see arch-physical-schema-diagrams).
---

# Generate Diagrams from Verified Technical Inputs

## Scope
In: machine-readable inputs — database schema/DDL, package manifests and
lockfiles, IaC and Kubernetes manifests, import graphs, API specs — from
which a diagram is generated rather than hand-drawn.
Out (see other skills): hand-authored view orchestration → `arch-diagram-workflow`;
schema table views and their conventions → `arch-physical-schema-diagrams`;
the manual claim/evidence ledger → `arch-evidence-model`.

## Workflow
1. **Verify inputs before generating.** Each input gets a provenance stamp:
   artifact, source location, revision/timestamp, and how extracted
   (`pg_dump @ rev 412`, `go list -deps @ a1b2c3`, `kubectl get -o yaml,
   context prod`). A generated diagram inherits its input's trust level —
   garbage manifests generate confident garbage (see `arch-evidence-model`).
2. **Pick the generator per input class and keep it inspectable**: SQL
   parsers → ER output, `go mod graph`/dependency-cruiser/import-graph
   tools → dependency views, Helm/Kustomize renders or `kubectl` exports →
   topology, OpenAPI → interface maps. Prefer free/open-source generators
   whose output you can read (see `arch-asset-licensing`); write thin
   scripts over structured dumps rather than regexing text.
3. **Separate static structure from runtime behavior — the skill's core
   rule.** Schemas, imports, and manifests show *static dependencies* (who
   references whom at build/deploy time). They never prove *runtime
   interactions* (who calls whom, in what order). A generated dependency
   graph must not be captioned as a call flow; runtime views need traces,
   logs, or code call sites as inputs (see `arch-service-api-views`).
   When both exist, produce two diagrams with two provenance sets.
4. **Filter at generation time, not after.** Generators emit everything;
   apply the viewpoint's scope filter (package prefixes, namespaces,
   schema names) in the generator and record the filter used — "all Go
   internal packages, stdlib excluded" — so regeneration is reproducible
   (see `arch-viewpoints`, `arch-large-diagrams` for split axes).
5. **Emit provenance into the artifact.** Generated diagrams carry a header
   or caption block: generator + version, inputs with revisions, extraction
   date, filter. A reader must be able to tell generated-from-what without
   asking (see `arch-diagram-source-control` for storing the generator
   script beside the output).
6. **Mark generated vs curated regions.** If a human adds interpretation
   (ownership notes, assumed edges) to generated output, those additions
   are visually and textually marked as curated — the provenance boundary
   stays visible (see `arch-review-assumptions`).
7. **Verify**: spot-check three elements and three edges against the raw
   inputs (the generator's own summary is not self-proof); re-run the
   generator on the same inputs — output must be deterministic (unstable
   ordering hides real diffs in regeneration noise, see
   `arch-reproducible-rendering`).

## Provenance header template

```text
Generated 2026-11-28 by schema-diag 0.4.1
Inputs: orders_ddl.sql (pg_dump @ mig-412), go.mod+go.sum @ a1b2c3
Filter: internal packages only; stdlib and test files excluded
Static structure only — runtime call order NOT implied.
```

## Rules

- Never caption a static-dependency generation as runtime interaction
  (step 3 is a hard rule).
- Never ship generated output without its provenance header (step 5).
- Never merge curated additions into generated content without marks
  (step 6).
- Never regenerate from newer inputs silently; a regeneration is a dated,
  recorded change (see `arch-current-future-state`).

## Done when

- Every input carries a verification stamp and the generator is recorded.
- Static vs runtime separation is explicit in diagram claims and captions.
- Filters are recorded and regeneration is deterministic.
- Curated additions are visibly distinct from generated content.
