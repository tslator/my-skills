---
name: arch-concurrency-views
description: Use when depicting processes, threads, queues, locks, and synchronization points. Covers surfacing races and deadlock risks and labeling scheduling assumptions without implying formal proof. Not for embedded task and interrupt design (see arch-task-interrupt-views), message ordering between services (see arch-sequence-diagrams).
---

# Create Concurrency and Synchronization Views

## Scope
In: a concurrent design or incident (threads, processes, queues, shared
state) that must be visualized to reason about races, deadlocks, and
scheduling assumptions.
Out (see other skills): embedded tasks/ISRs → `arch-task-interrupt-views`;
inter-service message order → `arch-sequence-diagrams`; event-broker topology
→ `arch-event-driven-views`; process/thread implementation choices are outside
this area's scope.

## Workflow
1. **Enumerate execution units.** Processes, threads, or workers with their
   trigger (request, timer, queue drain). Label each with what starts it and
   how many instances exist (1, N, unbounded) — instance count is where many
   bugs live (see `arch-evidence-model`).
2. **Draw shared resources as shared boxes**: databases, caches, files,
   in-memory structures, and the locks guarding them. An edge from an execution
   unit to a resource says "touches"; label read/write and lock held.
3. **Model queues explicitly** as buffers between producers and consumers with
   capacity and backpressure behavior (block, drop, grow). An unbounded queue
   drawn as a wire hides an outage mode.
4. **Mark synchronization points**: mutexes, semaphores, condition waits,
   barriers, transactions. When two units acquire the same locks in different
   orders, draw both acquisition orders — that picture *is* the deadlock
   scenario.
5. **State scheduling assumptions** in a notes box: "assumes single-threaded
   event loop", "preemption possible at any await". The diagram reasons about a
   model of scheduling; without the assumption list it implies false guarantees
   (see `arch-review-assumptions`).
6. **Verify by adversarial walk**: pick two units sharing a resource and ask
   "what if both reach this edge at the same time?" — the answer must be
   visible in the diagram (lock, queue, CAS, or a labeled race).

## Risk annotations

| Marker | Meaning |
|---|---|
| `RACE` on a resource edge | concurrent write without visible guard |
| `LOCK A → LOCK B` order labels | deadlock candidate when orders differ |
| `unbounded` on a queue | memory/outage risk to confirm |
| `single instance?` | verify assumption before trusting the view |

## Rules
- Never present the view as proof of correctness; it exposes risks, it does
  not eliminate them — say so in the caption.
- Never omit the scheduling-assumption notes box; a concurrency diagram
  without them reads as a guarantee (see `arch-acceptance-criteria`).
- Never draw threads for code that is actually single-threaded event-loop
  async; model the event loop and its callbacks instead.
- Never mix service-level async messaging into a thread-level view (see
  `arch-sequence-diagrams`, `arch-event-driven-views`).

## Done when
- Every execution unit shows trigger and instance count.
- Every shared resource shows its guard (lock/queue/transaction) or a labeled
  RACE.
- Lock acquisition orders are visible where multiple locks exist.
- Scheduling assumptions are listed and reviewed by someone who knows the
  runtime.
