---
name: cpp-real-time-execution
description: Use when C++ execution paths must meet timing bounds in firmware. Covers worst-case execution reasoning and path analysis, unbounded operation elimination, priority assignment and inversion analysis, critical section sizing, timing measurement hooks. Not for general throughput optimization (see cpp-benchmarking), RTOS primitive usage (see cpp-rtos-integration), interrupt mechanics (see cpp-interrupts-and-dma).
---

# Real-Time Execution in C++

## Scope
In: worst-case execution reasoning for C++ paths, eliminating unbounded operations from timed paths, priority assignment and priority-inversion analysis, critical-section sizing with cycle budgets, and timing instrumentation hooks that record observed maxima against budgets.
Out (see other skills): RTOS task/queue/mutex API usage → cpp-rtos-integration; ISR entry-exit and DMA mechanics → cpp-interrupts-and-dma; throughput optimization and benchmark methodology → cpp-benchmarking; allocation strategy that replaces `malloc` on timed paths → cpp-resource-constrained-programming; host threading models → cpp-concurrency-and-coroutines; hardware-in-the-loop timing rigs → cpp-embedded-verification.

## Workflow
1. **Write the timing contract per path**: period, deadline, allowed jitter, and the path's entry point, in one table. A path without a recorded deadline cannot be analyzed — refuse to optimize it and say so.
2. **Derive a WCET estimate per path**: bound every loop and branch by hand from worst-case input, annotate each bound in a code comment (`// bounded: <= 64, sensor frame count`); use a static WCET tool (otawa, aiT) when the safety level justifies the setup, otherwise a hand path analysis with per-instruction cycle counts from the core documentation.
3. **Eliminate unbounded operations from timed paths** using the table below. Decision rule: any call without a documented worst-case bound is either given a contract bound in a comment or moved off the path — "usually fast" is not an analysis.
4. **Assign priorities**: rate-monotonic (shorter period, higher priority) for periodic tasks; switch to deadline-monotonic when deadlines are shorter than periods. Every deviation from the assignment needs a written justification.
5. **Run the inversion analysis**: for each shared resource, ask whether a low-priority holder can block a high-priority waiter directly or transitively. Fix with a priority-inheritance mutex; choose a priority-ceiling protocol when the analysis must prove a bound rather than argue one.
6. **Size critical sections**: give each a cycle budget in a comment; no loops, blocking calls, or unproven virtual-dispatch chains inside. Prefer scheduler-lock over full interrupt-disable unless the section must also cover interrupt latency → cpp-interrupts-and-dma.
7. **Instrument and verify**: hooks at path entry/exit record the observed maximum; ship only when max < budget < deadline with margin, and re-measure after any toolchain or optimization change.

## Unbounded operation elimination
| Construct on a timed path | Why the worst case is unbounded | Fix |
|---|---|---|
| `malloc`/`new`/`free`/`delete` | allocator search cost depends on fragmentation history | static pools → cpp-resource-constrained-programming |
| `throw`/unwinding | unwind cost scales with frame depth and personality-table search | error codes; disable exceptions → cpp-resource-constrained-programming |
| recursion | depth is input-dependent unless proven | convert to iteration with an explicit bound |
| unbounded `while` on external state | device may never set the condition | bounded retries plus a timeout branch |
| `std::string`/`std::vector` growth | reallocation copies and hits the allocator | fixed containers → cpp-resource-constrained-programming |
| library calls with no documented bound (e.g. `strtok` on untrusted text) | cost scales with data nobody bounded | bound the input length by contract, in a comment |
| `printf`/logging on the hot path | formatting cost varies with format and buffer state | record timestamps, format offline |
Virtual dispatch is bounded in instruction count; keep it, but note that cold-icache misses make it a first suspect when measurements exceed the estimate.

## Priority inversion and protocols
Classic hazard: H waits on a mutex held by L while M preempts L — H's block time is unbounded.
| Protocol | Mechanism | Use when |
|---|---|---|
| plain lock | none | single-priority context only; never across a priority boundary |
| priority inheritance | holder temporarily runs at the highest waiter's priority | default for mutexes shared across priorities (FreeRTOS mutexes and Zephyr `k_mutex` inherit) |
| priority ceiling | holder is raised to the ceiling priority of the resource | analysis must prove a bound; ceiling = highest priority of any task using the resource, documented per resource |
Inheritance fixes unbounded inversion but still composes across nested locks; keep lock nesting depth at most two and document the lock order.

## Timing hooks
```c
// Cortex-M DWT cycle counter: initialize once at startup, read around the path.
CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
DWT->CYCCNT = 0U; DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

uint32_t t0 = DWT->CYCCNT;
control_loop();                       // the timed path
uint32_t dt = DWT->CYCCNT - t0;       // hook cost is a few cycles
if (dt > g_wcet_observed) g_wcet_observed = dt;   // plain store, print offline
```
- Readable from a debugger or dumped over a low-priority channel; never format or transmit inside the timed path.
- Toggle a GPIO at path entry/exit when the hook itself must not perturb timing; measure with a logic analyzer.
- Keep hooks compiled in during bring-up; in release keep them only if measured overhead is under 1% of the budget, otherwise gate them behind a build option.

## Rules
- Never call `malloc`, `new`, `free`, or `delete` on a path with a deadline; static pools only.
- Never let an exception unwind across a timed path; timed code is `noexcept` by policy.
- Never recurse on a timed path; convert to iteration with an explicit, commented bound.
- Never share a resource across priorities with a non-inheriting lock; every shared resource names its protection protocol in a comment.
- Never put a loop, blocking call, or unproven dispatch chain inside a critical section; critical sections carry a cycle budget comment and the measured max stays under it.
- Prefer rate-monotonic priority assignment unless deadlines differ from periods; justify every deviation in writing.
- Never ship a timed path without a recorded observed maximum from the instrumentation, dated against the current toolchain and optimization level.

## Done when
- Every timed path appears in the contract table with period, deadline, WCET estimate, and measured maximum, and max < budget < deadline with at least 20% margin to the deadline.
- A grep of timed-path sources shows no allocator calls, no exception constructs, no recursion, and every loop carries a bound comment.
- Every shared resource lists its protection protocol (inheritance or ceiling with the ceiling value), and no cross-priority resource uses a plain lock.
- Every critical section has a cycle budget comment and a measured maximum below it.
- The instrumentation hooks exist in the build, their overhead is quantified, and the recorded maxima were produced with the shipping optimization level.
