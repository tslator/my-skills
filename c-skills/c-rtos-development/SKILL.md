---
name: c-rtos-development
description: Use when building on FreeRTOS or Zephyr. Covers task creation and priorities, stacks and watermark checks, queues, semaphores, mutexes and priority inheritance, timers, tickless idle, Zephyr devicetree and Kconfig integration, common deadlock patterns. Not for bare-metal superloops (see c-bare-metal-scheduling), Linux threads (see c-threads-in-linux), latency budgets on Linux (see c-linux-realtime).
---

# RTOS Development

## Scope
In: task/priority design, stack sizing and watermarks, queues/semaphores/mutexes, software
timers, tickless idle, Zephyr devicetree + Kconfig, deadlock patterns.
Out (see other skills): superloop architecture → c-bare-metal-scheduling, Linux pthreads →
c-threads-in-linux, ISR internals → c-embedded-interrupts-and-dma, power budget method →
c-low-power-design, size work → c-memory-constrained-programming.

## Workflow
1. **Design tasks around blocking boundaries, not code sections**: a task exists where the
   logic genuinely waits (sensor read, protocol handshake). Everything short and periodic
   stays in one superloop task → c-bare-metal-scheduling; 20 tasks usually means the
   decomposition is wrong.
2. **Set priorities by deadline urgency, then never touch them ad hoc**: document the
   priority map; highest priority = most urgent deadline, not most important feature.
   Verify no task busy-polls at high priority — that starves everything below.
3. **Size stacks from measurement**: create with a generous size, run worst case, read
   the high-water mark (`uxTaskGetStackSpace` / Zephyr `CONFIG_THREAD_STACK_INFO` +
   `kernel stacks`), then set size = measured × 1.5. Re-check after every merge.
4. **Communicate with queues, synchronize with mutexes (with inheritance), signal with
   semaphores** — and never take two mutexes in different orders in different paths:
   one global lock order, same rule as kernels → c-kernel-synchronization for the theory.
5. **Watch the classic deadlocks**: priority inversion (use mutexes, never plain
   semaphores, for ownership), blocking calls inside ISR (`FromISR` variants only),
   waiting on a queue that only a starved task feeds, and software-timer callbacks that
   block the timer task.
6. **Verify**: run with configCHECK_FOR_STACK_OVERFLOW + watermark logging in CI, a
   deadlock-hunting soak (toggle all inputs, power-cycle radios), and the watchdog fed
   only by an idle hook or a lowest-priority liveness task → c-embedded-testing.

## FreeRTOS essentials
```c
xTaskCreate(control_task, "ctrl", 512, NULL, prioCTRL, &hCtrl);
QueueHandle_t q = xQueueCreate(8, sizeof(sample_t));
xQueueSend(q, &s, pdMS_TO_TICKS(10));            /* task context */
xQueueSendFromISR(q, &s, &woken);                /* ISR: never the plain call */
xSemaphoreTake(m, portMAX_DELAY);                /* mutex: xSemaphoreCreateMutex */
xTimerCreate("wd", pdMS_TO_TICKS(500), pdTRUE, NULL, wdt_cb);
```
- `configCHECK_FOR_STACK_OVERFLOW=2` in dev builds; watermarks via
  `uxTaskGetStackSpace` logged periodically in test builds.
- Mutexes do priority inheritance; binary semaphores do not — using a semaphore for
  ownership is textbook priority inversion.
- `configUSE_TIMERS` callbacks run in the timer task at a fixed priority: keep them
  non-blocking; a blocking timer callback starves every timer.
- Tickless idle (`configUSE_TICKLESS_IDLE=1`) for battery builds → c-low-power-design;
  verify `vTaskDelay` accuracy across sleep gaps (drift bugs are classic).
- Heap: `heap_4.c` for fragmentation resistance; better, size statically where possible →
  c-memory-constrained-programming.

## Zephyr essentials
- Devicetree declares the hardware (`boards/`, overlays for your board), Kconfig selects
  drivers and kernel options; code uses `DEVICE_DT_GET` + driver APIs instead of vendor
  HAL → c-peripheral-drivers for the driver side.
- `K_THREAD_STACK_DEFINE` + `k_thread_create`; `k_msgq`/`k_fifo`/`k_pipe` for message
  passing; `k_mutex` has inheritance; `k_timer` runs in ISR context (no blocking!),
  `k_work_delayable` for sleepable deferred work.
- `west build -b <board>` + `west flash`; `prj.conf` is the Kconfig diff — keep it small
  and commented; `menuconfig` for exploration.
- Stack overflows: `CONFIG_HW_STACK_PROTECTION` (MPU) or `CONFIG_STACK_SENTINEL` at
  minimum; `CONFIG_THREAD_ANALYZER` for watermarks in test builds.

## Deadlock and starvation patterns to hunt
| Pattern | Symptom | Fix |
|---|---|---|
| Priority inversion | urgent task slow under load | mutex with inheritance; raise ceiling if supported |
| Blocking in ISR | silent hang / assert | `FromISR` APIs; defer via queue |
| Lock-order cycle | hang under specific interleaving | global order; single-owner design |
| Timer-task blocking | all timers stop | non-blocking timer callbacks |
| Starved feeder task | queue empty, high task waits | priority map review; add timeout + retry path |
- Every blocking wait gets a timeout and a defined timeout path — `portMAX_DELAY` is for
  proven-liveness waits only, and each one must be justified in a comment.

## Rules
- Never call non-`FromISR` RTOS APIs from interrupt context; static-analyzer or assert.
- Never use a binary semaphore for mutex duty (no inheritance = inversion).
- Never take two mutexes without a documented global order; never hold across waits.
- Never block in a software-timer callback or Zephyr `k_timer` handler.
- Never set a task priority without updating the documented priority map.
- Always give every blocking call a timeout path unless the wait is provably finite.

## Done when
- Priority map and stack watermarks (≤ ~66 % used) are documented and in CI logs.
- Stack-overflow check + MPU protection enabled in dev builds; soak (≥ 24 h) with no
  overflow, no missed watchdog, no starvation counters → c-embedded-testing.
- All ISR paths use `FromISR` APIs (grep + runtime assert audit).
- Tickless idle (if used) verified: sleep current correct and `k_timer`/`vTaskDelay`
  accuracy within spec after wake → c-low-power-design.
- Deadlock review: every multi-lock path follows the documented order (review checklist).
