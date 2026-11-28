---
name: c-concurrency-and-atomics
description: Use when writing portable concurrent C or choosing a concurrency model. Covers C11 threads.h, stdatomic.h orders and operations, mutexes and condition variables, lock-free building blocks, false sharing, the portable-versus-pthreads-versus-RTOS-versus-kernel decision table. Not for pthreads-specific APIs (see c-threads-in-linux), kernel locking rules (see c-kernel-synchronization), scheduling latency budgets (see c-linux-realtime).
---

# Concurrency and Atomics

## Scope
In: portable C11 threads and atomics, mutex and condvar discipline, memory orders, and
picking the one concurrency level a project uses.
Out (see other skills): pthread attributes, affinity, naming, cancellation → c-threads-in-linux;
RT scheduling → c-linux-realtime; kernel locking → c-kernel-synchronization; signals →
c-processes-and-signals; TSan build flags → c-sanitizers-and-runtime-checks; C++ threading.

## Workflow
1. **Pick one abstraction level for the whole project** from the table below; mixing levels
   in one module hides the race from every tool.
2. **Ask whether threads are needed at all**: single-threaded plus message passing beats every
   lock; then prefer a mutex over lock-free, going lock-free only with a measured reason and a
   verifier (see c-sanitizers-and-runtime-checks).
3. **Write the synchronisation contract** before the code: which lock guards which data, the
   global lock order, and which memory order publishes each shared field.
4. **Start at the strongest order** (`seq_cst` is the default); weaken to acquire/release only
   where a profile justifies it, recording the reason in a comment.
5. **Verify**: TSan build-and-run matrix, then a seeded stress loop over thread counts; a bug
   that never reproduced under TSan is not fixed.

## Choosing the abstraction level
| Level | API | Use when | Watch out |
|---|---|---|---|
| Portable C11 | `threads.h`, `stdatomic.h` | new code on a toolchain that ships them | support is uneven: glibc only since 2.28, MSVC lacks `threads.h`, so most real projects use pthreads |
| POSIX userspace | pthreads | Linux userspace products | API specifics → c-threads-in-linux |
| RTOS API | task, queue, semaphore calls | firmware on FreeRTOS, Zephyr, … | → c-rtos-development |
| Kernel | spinlocks, mutexes, RCU | kernel modules | → c-kernel-synchronization |

One level per project; mixed levels mean TSan, lockdep, and review each see half the locking.

## Portable C11 threads
```c
mtx_init(&q.m, mtx_plain);    /* mtx_plain | mtx_recursive | mtx_timed | mtx_trylock_ret */
cnd_init(&q.cv);
mtx_lock(&q.m);
while (q.count == 0) cnd_wait(&q.cv, &q.m);  /* holds m while waiting; wakes may be spurious */
q.count--;
mtx_unlock(&q.m);
cnd_signal(&q.cv);            /* cnd_broadcast when every waiter may proceed */
thrd_t t;
thrd_create(&t, worker, &q);  /* worker: int (*)(void *) */
thrd_join(t, &rc);            /* or thrd_detach(t): exactly one, per thread */
```
`mtx_timed` is required for `cnd_timedwait` and `mtx_lock_for`; `mtx_trylock_ret` makes
`mtx_trylock` return a portable status. If the target lacks `threads.h`, use pthreads for the
whole project, not a shim that mixes both.

## C11 atomics and memory orders
`_Atomic int ready;` and `atomic_int` are the same type; `_Atomic` qualifies any trivially
copyable type. Every operation (`atomic_load`, `atomic_store`, `atomic_fetch_add`,
`atomic_compare_exchange_*`) defaults to `memory_order_seq_cst`.

| Order | One-line meaning |
|---|---|
| `relaxed` | no ordering, only atomicity and modification order |
| `acquire` / `release` | pair: release on the publishing store, acquire on the consuming load |
| `acq_rel` | both at once, for read-modify-write operations |
| `seq_cst` | single total order across all threads; the default |

Publish/consume — the payload is ordinary data; the ordering is what makes it visible:
```c
int *payload;  _Atomic int ready;
/* producer */
payload = build();
atomic_store(&ready, 1, memory_order_release);   /* payload writes happen-before */
/* consumer */
if (atomic_load(&ready, memory_order_acquire)) use(payload);
```
CAS retry — `expected` must be an lvalue: on failure the actual value is written back into it:
```c
int expected = atomic_load(&counter, memory_order_relaxed);
int next;
do {
    next = expected + 1;
} while (!atomic_compare_exchange_weak(&counter, &expected, next));
```
Use `_weak` inside a loop (spurious failure allowed, cheaper); `_strong` only outside loops.

## Failure modes
- **Data races are UB**, not "benign torn reads": any two accesses to one object, one a
  write, unsynchronised — the compiler may exploit it → c-undefined-behavior-and-portability.
- **`volatile` is not synchronisation**: it defeats compiler caching only — no ordering, no
  atomicity. Its one correct use is a `sig_atomic_t` flag set by a signal handler.
- **Check-then-act**: `if (atomic_load(&n) < MAX) atomic_fetch_add(&n, 1);` — the check is
  stale the moment another thread runs; do it in one RMW (CAS, or add-then-rollback).
- **False sharing**: two atomics in one cache line hammered by different cores pay a coherence
  miss each. Pad with `_Alignas(64)`, confirm with `perf c2c` → c-performance-tracing.
- **Deadlock**: impose one global lock order and take locks in it; `PTHREAD_MUTEX_ERRORCHECK`
  catches self-deadlock in `-DDEBUG` builds; keep critical sections free of blocking calls.
- **Priority inversion**: a low-priority lock holder blocks a high-priority waiter →
  c-linux-realtime for priority inheritance and ceiling protocols.
- **Spinlocks** are only correct when you can guarantee the holder runs: no preemption, or
  you hold a RT priority. On a preemptive general-purpose OS, sleep on a mutex instead.

## Rules
- Never mix abstraction levels in one module (e.g., atomics bypassing the guarding lock).
- Never use `volatile` for inter-thread synchronisation; use `_Atomic`.
- Never call a data race benign; it is undefined behaviour.
- Never weaken a memory order without a measured reason recorded in a comment.
- Never hold a lock across a callback, I/O, or any blocking call.
- Never ship lock-free code without a verifier: TSan plus a stress test that fails without it.
- Prefer `atomic_compare_exchange_weak` inside a loop; `_strong` only outside loops.

## Done when
- The project names one concurrency level, and no module mixes `threads.h`, pthreads, and
  RTOS calls.
- Every shared field has a documented guard: a named mutex or a named memory order.
- The TSan build (`-fsanitize=thread`) runs the full suite at two or more thread counts in a
  seeded repeat loop and reports zero races (it cannot see atomics misuse in code that
  bypasses the atomics it models).
- The reproduction for every fixed concurrency bug fails without the fix and passes with
  it, under TSan.
- `perf c2c` shows no hit-line contention on hot atomics, or the padding is documented.
