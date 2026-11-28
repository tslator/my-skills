---
name: arch-validate-implementation-evidence
description: Use when a diagram must be checked against supplied code, schemas, manifests, or configuration. Covers recording evidence locations and unresolved differences rather than silently reconciling them. Not for initial model extraction (see arch-evidence-model), auditing assumptions in existing diagrams (see arch-review-assumptions).
---

# Validate Diagrams Against Implementation Evidence

## Scope
In: a finished (or draft) diagram plus supplied implementation artifacts —
source at a commit, schema dumps, manifests, IaC, config.
Out (see other skills): building the model while creating a diagram →
`arch-evidence-model`; speculative-content audits without fresh artifacts →
`arch-review-assumptions`; view-to-view agreement →
`arch-validate-cross-view`.

## Workflow
1. **Pin the evidence set**: repo commit, migration revision, cluster
   context, IaC state version — recorded with date. A validation against
   "current main" tomorrow proves nothing about today's diagram (see
   `arch-reproducible-rendering` for the pinning mindset).
2. **Extract the as-built fact set** from the pinned artifacts: services and
   calls from code/config, tables from the schema dump, workloads from
   manifests. Reuse the `arch-evidence-model` ledger format — but here the
   diagram is the claim under test, not the output.
3. **Diff diagram claims against facts, element by element and edge by
   edge.** Each comparison lands in one of four buckets:
   - `match` — cite the evidence location;
   - `diagram-extra` — element/edge with no evidence (stale or aspirational);
   - `evidence-extra` — real thing missing from the diagram (omission);
   - `conflict` — both exist and disagree (direction, protocol, ownership).
4. **Record, do not silently reconcile — the integrity rule.** The diff
   table is the deliverable. Fixing the diagram is a separate, visible edit
   after the requester decides which side is authoritative; quietly editing
   the diagram to match code (or code claims to match the diagram) destroys
   the finding (see `arch-review-assumptions`).
5. **Prioritize conflicts by decision impact**: a missing edge on the
   incident path outranks a cosmetic label mismatch; order the report by
   the diagram's stated purpose (see `arch-diagram-purpose`).
6. **Re-run after fixes**: each accepted fix gets re-checked against the same
   pinned evidence; the report closes row by row.
7. **Verify**: every `match` row survives "show me the line"; the report
   accounts for 100% of diagram elements and edges — unaccounted means
   unchecked.

## Diff report template

| Claim (diagram) | Evidence | Verdict | Decision |
|---|---|---|---|
| orders-api → payments (HTTP) | `handlers.py:88` @a1b2c3 | match | — |
| payments → fraud-svc | not found @a1b2c3 | diagram-extra | keep: proposed, label |
| redis cache (in code) | `settings.py:12` | evidence-extra | add to diagram |
| sync call (diagram) vs async (code) | `publisher.py:44` | conflict | requester decides |

## Rules
- Never edit the diagram inside this workflow; fixes are a separate pass
  with the requester's decision recorded (step 4).
- Never validate against unpinned or partially supplied evidence; missing
  inputs are `unknown`, not `match` (step 1).
- Never average results ("80% consistent"); report per-row verdicts (step 3).
- Never treat this as a one-time gate; staleness returns it (see
  `arch-current-future-state`).

## Done when
- Evidence pins are recorded.
- Every diagram element and edge has a verdict row with a citation or an
  explicit no-evidence mark.
- Conflicts and extras carry requester decisions, not silent fixes.
- Post-fix re-checks close every accepted row.
