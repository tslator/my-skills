---
name: c-kernel-synchronization
description: Use when protecting shared state in kernel code. Covers spinlock versus mutex versus semaphore selection and context rules, raw and bh variants, RCU read and update sides, atomics and bitops, per-CPU data, lock ordering and lockdep evidence, sleeping-in-atomic bugs. Not for userspace locking (see c-threads-in-linux), portable C11 atomics (see c-concurrency-and-atomics), interrupt handler structure (see c-kernel-interrupts-and-deferred-work).
---

# Kernel Synchronization

## Scope
In: spinlock/mutex/semaphore selection and context rules, `_irq`/`_bh` variants, RCU,
atomics and bitops, per-CPU data, lock ordering, lockdep evidence, sleeping-in-atomic bugs.
Out (see other skills): pthreads and C11 atomics → c-threads-in-linux and
c-concurrency-and-atomics, IRQ handler anatomy → c-kernel-interrupts-and-deferred-work, userspace shared
memory → c-inter-process-communication, latency budgets → c-linux-realtime.

## Workflow
1. **Write the locking plan before the code**: for each shared object, name the guard
   (lock, RCU, per-CPU, atomic) and the contexts that touch it (process, bh, IRQ). The
   context matrix picks the primitive; guessing picks a deadlock.
2. **Pick by sleepability and hold time**: sleeping code → mutex; short atomic-context
   critical sections → spinlock; IRQ-shared data → `spin_lock_irqsave`; rare-read/hot-read
   data → RCU; single-word counters/flags → atomics or bitops; per-CPU data with
   `this_cpu_*` needs no lock at all for the local CPU.
3. **Encode context in the lock call**: `spin_lock_irq`/`_irqsave` when an IRQ handler can
   take the same lock, `_bh` when a tasklet/softirq can, plain `spin_lock` only when no
   bottom half contends.
4. **Establish and document a global lock order**; run lockdep in every dev/test boot and
   read the full report — the first warning names the real bug → c-kernel-debugging-tracing.
5. **Verify**: `CONFIG_PROVE_LOCKING` + `DEBUG_ATOMIC_SLEEP` boot, stress test with
   concurrent paths, and `lockdep` clean; RCU paths under `CONFIG_PROVE_RCU`.

## Selection matrix
| Situation | Primitive | Why |
|---|---|---|
| Process ctx only, may sleep | `mutex` | sleeps, debuggable ownership |
| Atomic ctx (IRQ/softirq) | `spinlock` | busy-wait, no sleep allowed |
| Same data in process + IRQ | `spin_lock_irqsave` | prevents self-deadlock from IRQ on same CPU |
| Process vs tasklet/softirq | `spin_lock_bh` | disables bottom halves on this CPU |
| Read-mostly, latency-sensitive reads | RCU | readers lock-free |
| One counter/flag | `atomic_t` / `clear_bit` etc. | lock-free single word |
| Per-CPU stats | `per_cpu` + `this_cpu_add` | no cross-CPU traffic |
| Counted resource with sleep | semaphore (rare) | legacy; prefer completion/waitqueue |

## RCU in one screen
```c
/* read side: no locks, may not block (unless SRCU/bpf) */
rcu_read_lock();
p = rcu_dereference(gbl);
if (p) do_with(p);
rcu_read_unlock();

/* update side */
p = kmalloc(sizeof *p, GFP_KERNEL);
INIT_HLIST_NODE(&p->hnode);
rcu_assign_pointer(gbl, p);            /* publish */
...
hlist_del_rcu(&old->hnode);
call_rcu(&old->rcu, free_cb);          /* or kfree_rcu(old, rcu) */
```
- Readers never block in classic RCU sections; a `mutex_lock` inside `rcu_read_lock` is a
  bug (use SRCU if you truly need blocking) → c-linux-realtime for preemption models.
- The grace period guarantees pre-existing readers finished; you may free only after it —
  `kfree_rcu`/`call_rcu`, never plain `kfree` after `hlist_del_rcu`.
- `rcu_dereference` pairs with `rcu_assign_pointer`; `rcu_access_pointer` when you only
  test for NULL. `PROVE_RCU` catches missing annotations.

## Ordering and context discipline
- One global order (e.g., device_lock → state_lock → stats_lock), documented at the top of
  the driver; nested in that order or `mutex_lock_nested` with an annotated subclass.
- Never sleep while holding a spinlock — `might_sleep()` and `DEBUG_ATOMIC_SLEEP` exist to
  make this loud; never "fix" the warning by disabling debug.
- `raw_spinlock_t` only for PREEMPT_RT-exempt contexts (scheduler internals); drivers
  almost never need it.
- Completion (`struct completion`) for one-shot "wait until done" → pair with IRQ
  callbacks → c-kernel-interrupts-and-deferred-work; waitqueues for conditional sleeps →
  c-kernel-char-devices.
- Per-CPU counters aggregated with `get_cpu_ptr`/`put_cpu_ptr` or `for_each_possible_cpu`
  in sysfs readers; `preempt_disable` windows stay tiny.

## Reading lockdep output
- "possible circular locking dependency" = two locks taken in opposite orders somewhere —
  fix the order, do not annotate it away.
- "scheduling while atomic" = sleep inside spinlock/IRQ-off: find the sleeping call
  (`copy_to_user`, `kmalloc(GFP_KERNEL)`, `msleep`) at the printed stack.
- Inconsistent lock state warnings name the exact IRQ-context mismatch from rule 3.

## Rules
- Never hold a spinlock across anything that can sleep, including `copy_*_user`.
- Never take locks in inconsistent orders; annotate unavoidable same-class nesting.
- Never block in an RCU read-side section (non-SRCU).
- Never free RCU-protected memory without a grace period (`call_rcu`/`kfree_rcu`).
- Never disable interrupts/preemption longer than a few instructions to "protect" data.
- Always match the lock variant to every context that touches the data (IRQ/bh matrix).

## Done when
- A `PROVE_LOCKING` + `DEBUG_ATOMIC_SLEEP` stress run reports zero lockdep/sleep-in-atomic
  warnings.
- The locking plan (object → guard → contexts table) exists in the code or docs and every
  shared field appears in it.
- All lock acquisitions follow the documented global order (review or sparse annotation).
- RCU paths pass `PROVE_RCU`; every `kfree` of published data is grace-period-safe.
- Contention profile (perf lock or per-CPU counters) shows no lock dominating unexpectedly
  → c-performance-tracing.
