---
name: arch-data-lineage-views
description: Use when showing where data originates, how it transforms, where it lands, and who owns it. Covers lineage chains and retention or classification annotations. Not for storage topology and replication (see arch-persistence-replication-views), security control overlays (see arch-sensitive-data-overlays).
---

# Create Data Lineage and Transformation Views

## Scope
In: a dataset or report whose provenance must be traceable: sources,
transformation steps, destinations, and ownership.
Out (see other skills): replication/caching topology →
`arch-persistence-replication-views`; classification and encryption overlays →
`arch-sensitive-data-overlays`; pipeline implementation detail →
`arch-service-api-views`.

## Workflow
1. **Anchor on one dataset.** Lineage views answer "where does this column/
   table/report come from and where does it go?" — pick the anchor dataset;
   full-catalog lineage is a tooling exercise (see `arch-generate-from-inputs`).
2. **Trace upstream to the system of record.** Each hop: source dataset →
   transformation (job, query, model) → output. Evidence from job definitions,
   SQL, or pipeline configs; a hop you cannot cite is an assumption (see
   `arch-evidence-model`).
3. **Trace downstream to consumers**: reports, models, exports, other teams'
   tables. Mark the terminal consumers — they define the blast radius of a
   schema change.
4. **Draw direction consistently**: origin on the left, destination on the
   right (or top-down); every edge is a real movement or derivation, labeled
   with the job name and cadence (`nightly dbt run`, `streaming CDC`).
5. **Annotate ownership and retention per node**: owning team, refresh
   schedule, retention period when documented. Ownership makes the view
   actionable; retention makes compliance questions answerable (see
   `arch-sensitive-data-overlays` for classification marks).
6. **Verify**: pick a surprising downstream value and walk it upstream to the
   system of record using only the diagram; a break in the chain is a missing
   hop to research (see `arch-validate-implementation-evidence`).

## Node/edge template

```text
[orders-db.public.orders]          owner: commerce · daily
   │ CDC (debezium, hourly)
   ▼
[lake.raw.orders]                  owner: data platform · 7y retention
   │ dbt: stg_orders → fct_orders (nightly)
   ▼
[warehouse.fct_orders]             owner: data platform
   ├─[looker: Revenue report]      owner: finance
   └─[churn_model.features]        owner: ML · assumption: backfill 2024-01
```

## Rules
- Never draw a hop without evidence (job file, query, config) or an
  `assumption` label (see `arch-evidence-model`).
- Never omit the owning team on a node; lineage without ownership cannot be
  acted on (see `arch-domain-context-maps` for team boundaries).
- Never present derived metrics without their transformation step; a metric
  with no visible derivation is a dispute waiting to happen.
- Never mix storage topology (replicas, caches) into a lineage view (see
  `arch-persistence-replication-views`).

## Done when
- Every node shows name, owner, and cadence/retention where documented.
- Every edge names the job/transformation that moves or derives the data.
- The chain from anchor dataset to system of record and to terminal consumers
  is walkable without external lookup.
- Assumption hops are labeled and listed for follow-up.
