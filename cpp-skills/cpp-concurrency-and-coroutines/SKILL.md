---
name: cpp-concurrency-and-coroutines
description: Use when writing threaded or coroutine-based C++ and choosing an execution model deliberately. Covers std::thread and jthread, mutex and lock discipline, atomics and memory ordering, coroutine lifetimes and cancellation, executors and task frameworks, data-race prevention. Not for process-boundary work (see cpp-processes-signals-and-ipc), race detection tooling (see cpp-sanitizers-and-dynamic-analysis), real-time scheduling analysis (see cpp-real-time-execution).
---

# Concurrency and Coroutines

## Scope
In: execution-model selection, thread lifecycle with `std::jthread` and `std::stop_token`, mutex and RAII-lock discipline, lock hierarchies, atomic protocols and memory orderings, coroutine frame ownership and cancellation, executor and task-framework choice, the shared-state contract that prevents data races.
Out (see other skills): process and IPC boundaries → cpp-processes-signals-and-ipc, TSan builds and race-report interpretation → cpp-sanitizers-and-dynamic-analysis, worst-case timing and priority analysis → cpp-real-time-execution, socket event loops and Asio wiring → cpp-networking-and-async-io, RTOS task synchronization → cpp-rtos-integration, error propagation contracts → cpp-error-handling.

## Workflow
1. **Choose the execution model** from the table below before writing any thread code. Many concurrent blocking waits → coroutines or an event loop; CPU-bound fan-out → a fixed pool; a handful of long-lived services → one `std::jthread` each.
2. **Prefer `std::jthread` over `std::thread`** for every owned thread: it joins in its destructor and hands the body a `std::stop_token`. Never `detach()`; a detached thread has no owner and no shutdown path.
3. **Classify every shared member** as immutable-after-start, mutex-protected, or atomic, and write the classification in a comment at the declaration. Unclassified shared state is a latent data race.
4. **Lock with RAII only**: `std::scoped_lock` when taking more than one mutex (it avoids deadlock internally), `std::lock_guard` or `std::unique_lock` for a single lock. Never call `lock()`/`unlock()` by hand.
5. **Fix a lock hierarchy**: write an explicit total order over the module's mutexes beside their declarations and acquire in that order. When two call paths genuinely collide, take both at once with `std::scoped_lock(m1, m2)` instead of picking an order.
6. **Downgrade atomics deliberately**: start from the release/acquire pair that publishes data, relax only with the written justification the ladder table demands; `seq_cst` is the safe default, not the design.
7. **Pair every condition variable with a predicate**: `cv.wait(lk, []{ return ready; });`. A bare `wait` is a lost-wakeup and spurious-wakeup bug.
8. **Coroutines — decide frame ownership first**: who allocates the frame (caller's task object, executor, heap `new`), who destroys it, and whether the awaiter must outlive each suspension. Write the answer in the awaitable's doc comment.
9. **Coroutines — plumb cancellation**: pass a `std::stop_token` (or the framework's token) into every awaitable and honor it inside `await_ready`/`await_suspend`, not only between awaits. A coroutine that ignores its token is uncancellable work.
10. **Executors**: adopt a named task framework rather than hand-rolling a scheduler; hand-rolling is justified only when the framework fails a measured allocation or latency budget.
11. **Verify**: run the stress test on a TSan build, and run a shutdown test that requests stop on every thread and coroutine and proves each exits.

## Execution model selection
| Workload | Model | Decision rule |
|---|---|---|
| CPU-bound fan-out (batch, parallel-for) | fixed thread pool | threads = `std::thread::hardware_concurrency()`; more only add context switches |
| Many concurrent blocking waits | coroutines on an executor, or one event loop | threads are the wrong unit when tasks mostly wait |
| A few long-lived services (dispatcher, logger) | one `std::jthread` each | explicit shutdown, trivially debuggable |
| Latency-critical single path | dedicated pinned thread | timing bounds → cpp-real-time-execution |
| Work that must be isolated or distributed | process boundary | → cpp-processes-signals-and-ipc |

## Locking and the hierarchy
```cpp
// Hierarchy (outermost first): db_mutex > index_mutex > cache_mutex
void Service::insert(Item i) {
    std::scoped_lock lk(db_mutex, index_mutex);  // both locks, deadlock-safe order
    db.push_back(std::move(i));
    index.rebuild();   // never call out while holding a lock
}
```
- Never invoke a callback, virtual function, or `co_await` while holding a lock: the callee may take locks in any order and inverts the hierarchy.
- Prefer shrinking critical sections over adding mutexes; one mutex guarding two unrelated structures is a future deadlock.

## Memory-ordering ladder
| Ordering | Sufficient when | Typical use |
|---|---|---|
| `relaxed` | the atomic stands alone — its value alone carries no other data | `fetch_add` on a metric, a statistics counter |
| `acquire`/`release` | one thread publishes data, another reads it only after observing the flag | ready-flag plus payload, SPSC ring head/tail |
| `acq_rel` | a read-modify-write both consumes and publishes | refcount decrement that may delete |
| `seq_cst` | several atomics must share one global order | multi-variable protocols, flags paired with flags |
`relaxed` suffices for a plain counter; it is never enough to publish memory written before the store.

## Coroutine frame lifetime and cancellation
```cpp
task<void> run(Session& s);                    // bug if s can die while run() is suspended
task<void> run(std::shared_ptr<Session> s);    // the frame keeps the session alive

task<void> poll(std::stop_token st) {
    while (!st.stop_requested())
        co_await poll_once(st);   // token honored inside the awaitable, not just between awaits
}
```
- A reference or pointer captured across a `co_await` must be owned by the frame or by a documented owner that outlives the task.
- Destroying a task handle before final suspension leaks the frame; the task type owns its frame or the executor promises to drive it to completion.
- Cancellation is cooperative: `stop_requested()` is a request, so every loop, wait, and await must honor it or the token is decoration.

## Rules
- Never leave a `std::thread` unjoined; prefer `std::jthread` for every owned thread, and never `detach()`.
- Never call `lock()`/`unlock()` directly; every lock is an RAII object scoped to the narrowest section that preserves the invariant.
- Never acquire two mutexes without a written hierarchy or a single `std::scoped_lock` taking both.
- Never run user callbacks, virtuals, or `co_await` while holding a lock.
- Never pick `seq_cst` by reflex where release/acquire is justified, and never use `relaxed` to publish data written earlier.
- Never capture by reference into a coroutine that can outlive the referent's owner.
- Never busy-wait on an atomic without `std::this_thread::yield()` or a backoff.

## Done when
- Every shared member carries its classification comment (immutable / mutex / atomic); no unclassified shared state remains.
- A grep finds no `std::thread` without a guaranteed join, no `.detach()`, and no bare `lock()`/`unlock()` calls.
- The lock hierarchy is written down and every multi-lock site follows it or uses `std::scoped_lock`.
- Every atomic operation names its memory order, and each non-default choice carries a one-line justification.
- The stress test passes on a TSan build and the shutdown test proves every thread and coroutine exits via its stop token.
- Every public awaitable documents frame ownership and whether the awaiter must outlive suspension.
