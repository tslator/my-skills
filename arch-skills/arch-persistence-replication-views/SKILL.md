---
name: arch-persistence-replication-views
description: Use when representing storage ownership, caches, replicas, partitions, and read/write paths. Covers annotating consistency assumptions and synchronization boundaries. Not for schema structure (see arch-physical-schema-diagrams), deployment topology (see arch-cloud-topology-views).
---

# Create Persistence and Replication Views

## Scope
In: the storage landscape of a system — primary stores, replicas, caches,
partitions — and the read/write paths that traverse them.
Out (see other skills): tables and constraints → `arch-physical-schema-diagrams`;
where things are deployed → `arch-cloud-topology-views`; backup/failover
infrastructure → `arch-availability-recovery-views`; data provenance →
`arch-data-lineage-views`.

## Workflow
1. **Draw the write path first.** One primary per dataset (or per partition)
   with the writer(s) that mutate it. Every dataset has exactly one
   authoritative write location — if two boxes write the same dataset, that is
   the finding the view exists to show (see `arch-evidence-model`).
2. **Attach read paths to the primary**: replicas, materialized views, caches,
   search indexes, each as a node fed by a labeled edge stating the
   synchronization mechanism and lag budget (`streaming, <1s`, `nightly job`,
   `write-through, TTL 5m`).
3. **Annotate consistency per edge**: strong, bounded-stale (with bound), or
   eventually consistent (unbounded). "Eventually" without a bound is an
   assumption to flag — readers will plan around it (see
   `arch-review-assumptions`).
4. **Show partitioning/sharding** when it changes the picture: shard key,
   number of shards, and cross-shard operations (scatter-gather reads, cross-
   shard writes) drawn as distinct edges — they are latency and failure hot
   spots.
5. **Mark ownership boundaries**: which team owns the storage, which own the
   writers; a cache owned by a different team than its source is a coordination
   risk worth labeling (see `arch-domain-context-maps`).
6. **Verify**: for each read path, answer "what does a reader see immediately
   after a write?" from the diagram alone — if the answer needs tribal
   knowledge, the synchronization boundary is missing.

## Edge annotation template

| Edge label | Meaning |
|---|---|
| `primary write` | authoritative mutation path |
| `streaming replica · strong · <1s` | sync mechanism + consistency + bound |
| `cache TTL 5m · stale reads OK` | cache policy stated |
| `scatter-gather across 8 shards` | cross-shard read fan-out |
| `assumed nightly · verify` | unverified hop (see `arch-evidence-model`) |

## Rules
- Never draw a replica or cache without its synchronization mechanism and
  staleness bound or an explicit assumption label.
- Never show two write paths to one dataset without marking the conflict as
  the finding (dual-writes are a design risk, not a layout choice).
- Never mix logical schema content (tables, columns) into this view (see
  `arch-physical-schema-diagrams`).
- Never imply infrastructure placement (regions, hosts) here (see
  `arch-cloud-topology-views`, `arch-availability-recovery-views`).

## Done when
- Every dataset has exactly one marked authoritative write path (or a flagged
  dual-write finding).
- Every read path carries mechanism + consistency + staleness bound.
- Partitioning and cross-shard operations are shown where relevant.
- Storage and writer ownership is labeled per node.
