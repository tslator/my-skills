---
name: arch-availability-recovery-views
description: Use when showing redundancy, failover, replication, backup, and fault domains. Covers labeling recovery objectives only when supplied. Not for runtime consistency protocols (see arch-persistence-replication-views), application resilience policy (see arch-resilience-views).
---

# Create Availability and Recovery Views

## Scope
In: the infrastructure-level continuity design — redundant components,
failover arrangements, replication for durability, backup and restore
dependencies, and fault-domain structure.
Out (see other skills): read/write consistency semantics →
`arch-persistence-replication-views`; timeouts/retries/circuit breakers →
`arch-resilience-views`; saga compensation → `arch-saga-views`; placement
detail → `arch-cloud-topology-views`.

## Workflow
1. **Map fault domains first.** Identify the failure units the design
   acknowledges: single node, rack/rack-equivalent, AZ, region, provider.
   Draw them as nested frames — the redundancy story is only meaningful
   relative to a named domain ("replicated across 3 AZs" vs "3 nodes, one
   AZ" are different claims).
2. **Mark redundancy per component with its domain**: `×2 in-AZ`,
   `Multi-AZ (auto-failover)`, `region-B read replica`. A component drawn
   once inside a domain it cannot survive is the single-point-of-failure
   finding this view exists to surface (see `arch-evidence-model` for
   sourcing from IaC and runbooks).
3. **Draw failover as a labeled mechanism, not a hope**: VIP float, DNS
   switchover, managed-DB automatic failover, manual runbook step. Manual
   failover is a real category — mark it and cite the runbook; an arrow that
   implies automatic behavior that requires a human is a lie by notation.
4. **Draw backup flows separately from replication.** Backup = snapshot/export
   to a target (with cadence and retention when documented); restore = the
   dependency chain to recover (backup store → tooling → target). A replica
   is not a backup — deleted data deletes on replicas too; if the design
   conflates them, that is the finding (see `arch-review-assumptions`).
5. **Label recovery objectives ONLY when supplied.** RTO/RPO numbers come
   from requirements, SLAs, or stakeholder statements; write them with their
   source, and where none exists write "no objective supplied" — never
   invent them (see `arch-acceptance-criteria`).
6. **Verify**: for each component, "which domain failure takes it down, and
   what replaces it?" must be readable from the view; for each backup, "when
   was a restore last exercised?" is either cited from a drill or flagged
   untested (see `arch-validate-implementation-evidence`).

## Annotation template

| Marker | Meaning |
|---|---|
| `×N · AZ-a/b/c` | redundancy count and fault domain |
| `auto-failover (managed)` | mechanism, automatic |
| `failover: runbook RB-12 · manual` | human step, cited |
| `backup: nightly → vault, 35d` | cadence + target + retention |
| `RTO 4h / RPO 15m (SLA §3.2)` | objective with source |
| `no objective supplied` | stated absence, not a gap to invent |

## Rules
- Never invent RTO/RPO values or imply them with adjectives ("highly
  available"); objectives are quoted or absent.
- Never present replication as backup protection; the two paths are drawn
  and labeled distinctly.
- Never mark failover automatic without evidence of the mechanism (see
  `arch-evidence-model`).
- Never mix application retry policy into this view (see
  `arch-resilience-views`).

## Done when
- Fault domains are drawn as frames and every component's redundancy names
  its domain.
- Failover mechanisms are labeled with automatic/manual distinction.
- Backup paths show cadence, target, and retention where documented; restore
  dependency chain is drawn.
- Recovery objectives appear only with a source, or are marked not supplied.
