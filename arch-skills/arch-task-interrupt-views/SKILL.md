---
name: arch-task-interrupt-views
description: Use when showing tasks, interrupt handlers, shared resources, IPC, and priorities on embedded targets. Covers labeling execution-context assumptions. Not for deadline and timing analysis (see arch-timing-lifecycle-views), generic thread and queue views (see arch-concurrency-views).
---

# Create Task and Interrupt Interaction Views

## Scope
In: an RTOS or bare-metal embedded target — its tasks, interrupt handlers,
priorities, shared resources, and inter-process communication.
Out (see other skills): deadlines and timing budgets →
`arch-timing-lifecycle-views`; generic host thread/queue views →
`arch-concurrency-views`; processor allocation →
`arch-hw-sw-allocation-views`; state semantics → `arch-state-machine-diagrams`.

## Workflow
1. **Enumerate execution contexts with their class**: tasks/threads (RTOS),
   ISRs (name the interrupt source: `TIM2_UP`, `CAN_RX0`), and bottom halves
   (deferred work: tasklets, workqueues, FreeRTOS timers). The ISR vs task
   distinction drives every rule below (see `arch-evidence-model` — source
   from the RTOS config and vector table).
2. **Draw the priority ladder explicitly.** Tasks get their configured
   priorities (`tskIDLE 0 … tskCTRL 5`); ISRs sit above all tasks with NVIC
   levels. Overlapping or mislabeled priorities are findings — the ladder is
   the diagram's backbone (see `arch-evidence-model`).
3. **Connect contexts to shared resources**: buffers, registers, stacks,
   peripherals. Label the protection mechanism on each edge: `mutex`,
   `queue`, `critical section`, `lock-free SPSC`, or `⚠ unprotected`.
   ISR→shared-data without a queue or atomic is the classic corruption bug;
   mark it.
4. **Draw IPC as named channels**: queues, mailboxes, signals, shared-memory
   rings — with producer and consumer contexts and capacity. An unbounded or
   unnamed IPC edge hides priority-inversion and overflow paths (see
   `arch-concurrency-views` for host-level analogues).
5. **Mark execution-context assumptions in a notes box**: "ISR < 10 µs, no
   blocking calls", "task stack sizes per map file", "priority inheritance
   enabled on mutex X". The view reasons about these assumptions; without
   them it implies guarantees (see `arch-review-assumptions`).
6. **Flag priority-inversion candidates**: a high-priority task blocked on a
   mutex held by a low-priority task, or an ISR storm starving a task — draw
   the chain when evidence exists (trace, code inspection).
7. **Verify**: for each shared resource, "which contexts touch it and what
   guards it?" is answerable from the view; for each ISR, "what does it do
   beyond set-flag-and-post?" — anything more is a labeled risk.

## Notes-box template

```text
Assumptions: FreeRTOS configMAX_PRIORITIES=7; mutexes use priority
inheritance; ISRs post-only to queues; stack usage per .map at rev 4.2.
```

## Rules
- Never draw an ISR calling blocking APIs (mutex, delay, printf); if the
  code does, that is the finding, styled as a violation (see
  `arch-validate-implementation-evidence`).
- Never omit priority numbers; "high priority task" is not checkable (see
  `arch-acceptance-criteria`).
- Never mix host-level thread vocabulary (pools, goroutines) into an RTOS
  view (see `arch-concurrency-views`).
- Never present worst-case behavior as measured; timing claims belong to
  `arch-timing-lifecycle-views` with measurement labels.

## Done when
- Every execution context is classified (task/ISR/bottom half) with its
  configured priority.
- Every shared resource shows its guard or an `unprotected` flag.
- IPC channels show names, direction, and capacity.
- Execution-context assumptions are listed and reviewed by firmware owners.
