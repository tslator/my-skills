---
name: c-bare-metal-scheduling
description: Use when structuring firmware without an RTOS. Covers superloop design, tick and interval scheduling, state machines, cooperative versus preemptive boundaries, priority and starvation analysis, jitter sources, watchdog integration. Not for RTOS primitives (see c-rtos-development), portable C11 threads (see c-concurrency-and-atomics), interrupt handler work (see c-embedded-interrupts-and-dma).
---

# Bare-Metal Scheduling

## Scope
In: superloop architecture, tick/interval scheduling, state machines, cooperative vs
preemptive boundaries, starvation and jitter analysis, watchdog integration.
Out (see other skills): RTOS tasks/queues → c-rtos-development, ISR internals and DMA →
c-embedded-interrupts-and-dma, C11 threads → c-concurrency-and-atomics, MCU clock/tick
hardware → c-microcontroller-fundamentals.

## Workflow
1. **Decide bare-metal vs RTOS explicitly**: superloop fits when every task is short
   (< ~1 ms) and deadlines are soft; if you have a blocking peripheral wait, a
   human-interface stack, or > ~5 concurrent concerns, adopt an RTOS →
   c-rtos-development. Record the decision in the README.
2. **Structure as: ISRs → flags/short queues; loop → run-to-completion tasks**. Every
   task is a function that returns; nothing in the loop may block. Blocking work either
   becomes a state machine or moves to an ISR-driven completion → c-peripheral-drivers.
3. **Schedule with a free-running tick** (SysTick/timer, 1 ms typical): each task gets a
   period and a `next_due`; use `if ((now - last) >= period)` unsigned arithmetic — never
   `now == deadline` (missed ticks then hang the task forever).
4. **Model anything with modes as an explicit state machine** (enum state + switch, or a
   table); implicit state spread across booleans is the failure mode of every legacy
   superloop.
5. **Analyze the loop budget**: sum worst-case task times (measure with GPIO toggle +
   logic analyzer, not guesses); loop period must stay below the tightest soft deadline
   with margin; a task that overruns is split or moved to ISR/event-driven design.
6. **Integrate the watchdog as the loop's heartbeat**: feed only after the loop completes a
   full pass — a stuck task then bites → c-microcontroller-fundamentals; verify with an
   injected hang → c-embedded-testing.

## The pattern
```c
static uint32_t tick;                       /* incremented in SysTick ISR */
void SysTick_Handler(void) { tick++; }

static bool due(uint32_t *last, uint32_t period)
{
    if ((uint32_t)(tick - *last) >= period) { *last = tick; return true; }
    return false;
}

int main(void)
{
    board_init();
    for (;;) {
        sensors_task();                     /* event-flag driven */
        if (due(&t_ctrl, 10))  control_task();      /* 10 ms */
        if (due(&t_comms, 100)) comms_task();       /* 100 ms */
        if (due(&t_hb, 1000))  heartbeat_task();    /* 1 s */
        wdt_feed();
    }
}
```
- Shared data between ISR and loop: single-word flags with `volatile` for the
  flag-itself case; anything multi-word needs a lock-free ring or double-buffer with an
  atomic index publish → c-embedded-interrupts-and-dma, c-concurrency-and-atomics.
- Tickless variant for power: compute next deadline, enter sleep with a timer wake →
  c-low-power-design.

## Starvation and jitter analysis
- Worst-case loop time = Σ worst-case task times + ISR load. Measure each with a GPIO pin
  toggle at task entry/exit and a logic analyzer capture over hours → c-embedded-testing.
- Jitter sources, in order of typical size: long ISRs (move work out →
  c-embedded-interrupts-and-dma), flash wait-states during writes (stall the bus),
  priority inversion via disabled interrupts windows, and a task that "usually" finishes
  fast.
- Priority among loop tasks is execution order: put tight-deadline tasks first in the
  loop; if that ordering becomes a maze, that is the signal for an RTOS →
  c-rtos-development.
- Deadline misses: count them (a counter per task, exposed over diagnostics); a system
  that never reports misses is not measured, not perfect.

## Cooperative vs preemptive boundary
- Bare-metal is cooperative by construction; the only preemption is ISRs. Keep ISR work
  to flag-setting and hardware acks → c-embedded-interrupts-and-dma.
- Long operations (flash writes, sensor conversions) become: start in task, complete in
  ISR/DMA callback setting a flag, finish in task → c-nvm-and-storage-embedded,
  c-embedded-interrupts-and-dma.
- Critical sections (`__disable_irq` windows) must be microseconds-scale; anything longer
  is a scheduling bug hiding as a driver bug → c-microcontroller-fundamentals.

## Rules
- Never block in the superloop (no busy-waits, no `delay_ms` beyond bring-up code).
- Never use `now == deadline` comparisons; only unsigned subtraction windowing.
- Never share multi-word state between ISR and loop without a ring buffer or atomic
  publish protocol.
- Never feed the watchdog outside the proven loop-completion path.
- Always keep ISR time + loop worst-case below the tightest deadline with ≥ 20 % margin.
- Always count and expose deadline misses; "it seems fine" is not evidence.

## Done when
- Measured worst-case loop period (logic-analyzer data) fits the tightest soft deadline
  with margin, over a multi-hour run.
- Every task's period, worst-case time, and deadline-miss counter is in the docs.
- Watchdog reset verified on an injected hang and the device recovers with logs intact →
  c-embedded-debugging.
- No blocking call, recursion, or `delay()` remains in the loop path (grep audit).
- The bare-metal vs RTOS decision is recorded with the measured numbers that justify it.
