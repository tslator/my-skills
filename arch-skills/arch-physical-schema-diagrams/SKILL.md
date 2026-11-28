---
name: arch-physical-schema-diagrams
description: Use when diagramming tables, keys, constraints, and relationships from verified schema definitions. Covers faithful rendering of existing schemas without inventing table or column names. Not for conceptual modeling (see arch-er-diagrams), generic generation pipelines (see arch-generate-from-inputs), schema discovery (see arch-evidence-model).
---

# Create Physical Schema Diagrams

## Scope
In: a verified schema source — DDL file, migration set, or live-database
introspection dump.
Out (see other skills): conceptual/logical modeling → `arch-er-diagrams`;
generic multi-input generation → `arch-generate-from-inputs`; ER syntax in
Mermaid → `arch-mermaid-design-diagrams`.

## Workflow
1. **Verify the schema source before drawing.** DDL must be the deployed
   version: migrations at the pinned release, or an introspection dump
   (`pg_dump --schema-only`, `SHOW CREATE TABLE`, `sqlite3 .schema`). A diagram
   of aspirational migrations is a lie with table names (see
   `arch-evidence-model`).
2. **Choose scope deliberately.** Whole-schema diagrams beyond ~20 tables are
   unreadable; select the tables answering the question and show boundary
   tables (referenced from inside the scope) as grayed context (see
   `arch-large-diagrams`).
3. **Render faithfully:**
   - table names and column names exactly as defined, case preserved;
   - PK marked, FKs drawn as relationships with ON DELETE/UPDATE behavior when
     it matters to the question;
   - unique, check, and not-null constraints shown where they encode business
     rules; column types as defined (`numeric(12,2)`, not `Money`).
4. **Surface the findings the schema hides**: FK-less "logical FKs" (column
   named `orders_id` with no constraint), composite keys, soft-delete columns,
   and tables with no relationship at all — annotate, do not silently fix (see
   `arch-validate-implementation-evidence`).
5. **Prefer generation over hand-drawing.** Use schema-visualization tooling
   (e.g., schemaSpy, tbls, DBeaker-style ER exporters — all free/open-source)
   to produce the base view, then curate (see `arch-generate-from-inputs`);
   hand-draw only the scoped subset when readability demands it.
6. **Verify**: diff the diagram's table/column list against the dump — zero
   invented names, zero omissions inside scope.

## Annotation conventions

| Marker | Meaning |
|---|---|
| gray table | out-of-scope boundary table |
| `⚠ no FK` | logical FK without a constraint |
| `⚠ no relations` | orphan table — confirm still used |
| `SD` column | soft-delete flag — query implications |

## Rules
- Never invent or prettify a table or column name; the physical view's value
  is exactness (see `arch-evidence-model`).
- Never present a physical diagram as the conceptual model; business meaning
  lives in `arch-er-diagrams`.
- Never include data rows or sample values that could be sensitive; structure
  only (see `arch-sensitive-data-overlays` for classification).
- Never mix the deployed schema and a proposed migration in one view; use
  current/proposed labeling (see `arch-current-future-state`).

## Done when
- The schema source (file/commit/dump timestamp) is recorded in the caption.
- Every in-scope table and column matches the dump exactly.
- FK behaviors and business-rule constraints relevant to the question are
  shown.
- Findings (missing FKs, orphans, soft deletes) are annotated, not hidden.
