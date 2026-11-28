---
name: c-kernel-interrupts-and-deferred-work
description: Use when handling interrupts and deferring kernel work. Covers request_irq and threaded IRQs, interrupt context rules, workqueues and delayed work, tasklets and softirq boundaries, timers and hrtimers, cancel and flush semantics, work flushing on remove. Not for MCU interrupt design (see c-embedded-interrupts-and-dma), locking rules (see c-kernel-synchronization), userspace signal handling (see c-processes-and-signals).
---

# Kernel Interrupts and Deferred Work

## Scope
In: hardirq handlers and threading, workqueues, tasklets/softirq boundaries, timers and
hrtimers, cancel/flush discipline, teardown ordering.
Out (see other skills): locking context matrix → c-kernel-synchronization, MCU interrupt
controllers → c-embedded-interrupts-and-dma, userspace signals → c-processes-and-signals,
DMA completion sources → c-kernel-memory-and-dma, latency tuning → c-linux-realtime.

## Workflow
1. **Split the handler at the top**: the hardirq does the bare minimum — ack the device,
   grab the status word, schedule the bottom half. Everything that can sleep goes to a
   threaded handler or work → c-kernel-synchronization for what "atomic context" forbids.
2. **Choose the bottom half by need**: threaded IRQ (`request_threaded_irq` with NULL
   primary handler or `IRQF_ONESHOT`) when the work is per-interrupt and ordered; workqueue
   when you need sleepable, deferrable, possibly concurrent work; tasklet only when you
   must run in softirq context with no sleeping (rare, often NAPI-adjacent); timer when the
   trigger is time, not hardware.
3. **One work item per device, not per event**: queue it; re-arming is implicit. Per-event
   `kmalloc`+`INIT_WORK` in a hot path is an allocation storm and an ordering bug factory.
4. **Cancel before free, in order**: `cancel_work_sync`/`cancel_delayed_work_sync`/
   `timer_delete_sync` in remove, *before* releasing the structures the callback touches;
   disable the IRQ source first → c-kernel-char-devices for the device teardown stack.
5. **Verify under stress**: generate interrupts faster than the bottom half consumes
   (flood mode), then remove the module mid-flood; no oops, no leaked work →
   c-kernel-debugging-tracing (lockdep, `debugobjects`).

## Hardirq rules
```c
static irqreturn_t foo_irq(int irq, void *data)
{
    u32 status = readl(fs->base + REG_STATUS);
    if (!(status & MY_BIT))
        return IRQ_NONE;                 /* shared line: not ours */
    writel(status, fs->base + REG_ACK);  /* ack fast */
    fs->last_status = status;
    schedule_work(&fs->work);            /* or: threaded handler does the rest */
    return IRQ_HANDLED;
}
request_threaded_irq(irq, NULL, foo_thread_fn, IRQF_ONESHOT | IRQF_SHARED, "foo", fs);
```
- In hardirq context: no sleeping (no `GFP_KERNEL`, no mutex, no `copy_*_user`), bounded
  runtime, and `IRQ_NONE` when the device wasn't yours — shared lines depend on it.
- `request_threaded_irq(irq, NULL, thread_fn, IRQF_ONESHOT, ...)` is the standard "thread
  everything" form: primary handler is the kernel's default, masking until the thread ran.
- Per-CPU affinity and `IRQF_NOBALANCING` only with measurements → c-linux-realtime.

## Deferred work selection
| Mechanism | Context | Ordering | Use when |
|---|---|---|---|
| Threaded IRQ | process, sleepable | per-IRQ, ordered | work belongs to the interrupt event |
| `work_struct` (system_wq) | process, sleepable | per-item, coalesced | generic deferral; use `alloc_ordered_workqueue` for device-ordered streams |
| delayed work / `timer_list` | timer bh (atomic!) → requeue work for sleeping | per-item | timeouts, polling intervals |
| tasklet | softirq, atomic | per-CPU, serialized | legacy; avoid in new code |
| hrtimer | hardirq by default | per-item | sub-jiffy precision → c-linux-realtime |

- Timer callbacks run in softirq/atomic context: a `timer_list` that needs to sleep must
  queue a work item — do not sleep in the timer itself.
- `mod_timer`/`mod_delayed_work` re-arm safely; a bare `del` + `add` pair races itself.
- WQ_MEM_RECLAIM workqueues are required for anything storage-path-like; `WQ_UNBOUND` for
  latency-insensitive bulk work.

## Cancel and flush semantics
- `cancel_work_sync()` = "not running, not queued, and I know it"; returns whether it was
  pending. `flush_work()` = "wait if running" without cancelling a queued instance.
- Never call `*_sync` cancel from the callback itself (self-deadlock) or while holding a
  lock the callback takes → c-kernel-synchronization.
- Teardown order: mask/disable device IRQ → `free_irq` (waits for handlers) →
  `cancel_*_sync` all work/timers → free resources. Reverse order = use-after-free that
  reproduces only in field → c-kernel-char-devices.
- `timer_delete_sync()` (was `del_timer_sync`) on an hrtimer is `hrtimer_cancel`; on a
  workqueue-backed timer, cancel the timer then flush the work.

## Rules
- Never sleep in hardirq or softirq context; let lockdep (`might_sleep`) catch you in dev.
- Never allocate per-event work items in the hot path; one preallocated item per device.
- Never free memory a timer/work may still reference; cancel-sync first, then free.
- Never return IRQ_HANDLED for a device that did not interrupt (shared-line corruption).
- Always pair every `request_irq` with `free_irq` in remove (devm_ variants preferred).
- Always ack/mask the device before unmasking a re-triggering line.

## Done when
- Flood test (interrupts at max rate) shows no lost events and bounded CPU (top: handler +
  thread within budget) → c-performance-tracing.
- Module remove during active interrupt flood completes cleanly, twice.
- lockdep and `PROVE_LOCKING` report nothing; `might_sleep` warnings are zero in dev builds.
- Every work/timer created has a matching cancel in the remove path (grep-audit passes).
- Shared-IRQ line: `cat /proc/interrupts` shows your count rising only for your device's
  events.
