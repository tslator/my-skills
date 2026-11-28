---
name: arch-resilience-views
description: Use when visualizing timeouts, retries, circuit breakers, bulkheads, and fallbacks. Covers distinguishing intended policy from observed behavior and recovery flows. Not for backup and failover infrastructure (see arch-availability-recovery-views), saga compensation (see arch-saga-views).
---

# Create Resilience and Failure-Path Views

## Scope
In: a call or event path whose failure handling must be visualized: timeouts,
retries, circuit breakers, bulkheads, fallbacks, and what recovery looks like.
Out (see other skills): backup/failover at infrastructure level →
`arch-availability-recovery-views`; saga compensation logic →
`arch-saga-views`; broker DLQ plumbing → `arch-event-driven-views`; incident
replay of one request → `arch-sequence-diagrams`.

## Workflow
1. **Start from the happy path spine** (from `arch-service-api-views` or
   `arch-sequence-diagrams`) and overlay policy at each edge. The spine keeps
   the view anchored; resilience constructs attach to calls, not float free.
2. **Annotate each call edge with its policy**: timeout (`t=2s`), retry
   (`r=3, backoff exp`), and whether the retry is safe (idempotent — see
   `arch-saga-views` for non-idempotent risk). Policy values come from config
   (resilience4j, istio, envoy, handler code), not from memory (see
   `arch-evidence-model`).
3. **Draw circuit breakers as gates** on the edge: closed → open → half-open,
   with the trip condition (`error-rate > 50%`) and what callers do while
   open — that behavior is the fallback, and it must be drawn, not implied.
4. **Draw fallbacks as alternate paths**: cached value, default response,
   queue-and-degrade, or fail-fast to the user. A breaker with no drawn
   fallback means callers get raw failures — say so on the diagram.
5. **Show bulkheads as resource partitions**: separate thread pools,
   connection pools, or rate-limit buckets per dependency, so one slow
   downstream cannot exhaust the shared pool. The partition boundary is the
   bulkhead; label capacity where known.
6. **Separate intended from observed.** Policy in config = intended; metrics,
   logs, or incident evidence = observed. Where they disagree (retry storm
   despite a breaker, timeouts unset in prod), draw the observed behavior in
   a distinct style and label it `observed` (see
   `arch-validate-implementation-evidence`).
7. **Verify**: for each dependency, ask "if it hangs, if it 500s, if it is
   down — what does the caller experience?" Each answer must be a drawn path.

## Policy legend template

| Marker | Meaning |
|---|---|
| `t=2s r=3(exp)` | timeout + retry policy on an edge |
| `CB: >50%/30s → open` | circuit breaker with trip condition |
| `fallback: cache` | alternate path while open |
| `bulkhead: pool=10` | isolated resource partition |
| `observed: no timeout set` | reality diverging from config |

## Rules
- Never draw retry without timeout; retry-on-hang multiplies outages — if
  that is the real config, it is the finding to show (see
  `arch-review-assumptions`).
- Never present intended policy as observed behavior; the two styles and
  labels are mandatory where evidence exists for either.
- Never mix infrastructure redundancy (replicas, failover clusters) into this
  view (see `arch-availability-recovery-views`).
- Never omit the fallback of a fallback; a degraded path that itself fails
  needs an exit marker (user-facing error, ops queue).

## Done when
- Every dependency edge carries its timeout/retry policy or an explicit
  "none configured" label.
- Every circuit breaker shows trip condition and its fallback path.
- Bulkhead partitions are drawn where resource isolation exists.
- Intended vs observed divergences are styled, labeled, and listed.
