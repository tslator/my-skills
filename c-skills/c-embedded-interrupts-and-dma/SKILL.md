---
name: c-embedded-interrupts-and-dma
description: Use when servicing MCU interrupts and DMA channels. Covers ISR structure and short handlers, critical sections and priority masking, NVIC priorities and tail chaining, DMA channel setup, double buffering and circular mode, cache maintenance and coherency, race analysis with the main loop. Not for kernel IRQ APIs (see c-kernel-interrupts-and-deferred-work), scheduling around ISRs (see c-bare-metal-scheduling), register-level access rules (see c-microcontroller-fundamentals).
---

# Embedded Interrupts and DMA

## Scope
In: ISR structure, critical sections and priority masking, NVIC priorities and tail
chaining, DMA channel setup, double buffering/circular mode, cache coherency, ISR↔loop
race analysis.
Out (see other skills): Linux IRQ APIs → c-kernel-interrupts-and-deferred-work, loop/task
structure → c-bare-metal-scheduling and c-rtos-development, register/clock rules →
c-microcontroller-fundamentals, peripheral driver APIs → c-peripheral-drivers.

## Workflow
1. **ISR contract: in and out fast.** Acknowledge the source, move a pointer or flag,
   exit. Anything taking more than a few µs belongs in the loop/RTOS task, triggered by
   what the ISR set → c-bare-metal-scheduling. Long ISRs are the number-one jitter source.
2. **Set NVIC priorities by urgency and never re-order casually**: fast, small ISRs
   (DMA, timer) above slow ones (UART bulk); document the priority map. Remember higher
   preemptive priority = lower NVIC number on Cortex-M, and that equal priorities never
   nest.
3. **Critical sections = priority masking, not global disable**: raise BASEPRI above the
   priority of the data-sharing ISRs (FreeRTOS `taskENTER_CRITICAL` does this) so the
   scheduler keeps ticking; `__disable_irq()` only for microseconds and only in leaf code.
4. **Use DMA for every sustained stream** (UART RX, ADC scan, SPI flash): memory↔peripheral
   channel, circular or double-buffer mode, transfer-complete + half-transfer interrupts;
   the CPU should only handle buffer boundaries → c-peripheral-drivers.
5. **Do the coherency check**: on parts with caches (Cortex-M7), DMA buffers need MPU
   non-cacheable marking or explicit clean/invalidate around every transfer — decide one
   policy per buffer and enforce it in code.
6. **Verify**: race review of every buffer shared between ISR/DMA and the loop (who writes,
   who reads, what publishes); then stress: flood the source, bit-flip timing with a
   debugger pause mid-transfer, and check checksums catch nothing is lost or torn →
   c-embedded-testing.

## ISR structure
```c
void DMA1_CH3_IRQHandler(void)          /* UART RX circular DMA */
{
    if (LL_DMA_IsActiveFlag_TC3(DMA1)) {
        LL_DMA_ClearFlag_TC3(DMA1);     /* clear FIRST: late clear = lost edge */
        rx_publish(dma_pos());          /* publish index atomically (single word) */
    }
}
```
- Clear the flag before doing work; a late clear can miss the next event or double-fire.
- Shared publication to the loop: single-word index with `volatile` (word-atomic on
  Cortex-M) or a ring buffer with ISR-owned write index and reader-owned read index →
  c-concurrency-and-atomics for the ordering rules.
- Tail chaining: back-to-back ISRs run without pipeline restore — it makes many small
  ISRs cheap, but one 50 µs handler then blocks every lower-priority IRQ for 50 µs;
  measure worst-case ISR load with GPIO toggles → c-bare-metal-scheduling.
- HardFault is an exception like any other: log R0-R3/R12/LR/PC/PSR from the stacked
  frame into the ring buffer, then reset → c-embedded-debugging.

## Critical sections and masking
- Rule: mask only the priorities that touch the data you are mutating; BASEPRI masking
  keeps higher-priority ISRs alive → keeps UART/DMA deadlines.
- Multi-word shared state needs either: ISR-only-writer + single-word publish, a lock-free
  ring (power-of-two size, index masking), or a masked section — "volatile struct" is
  none of these → c-concurrency-and-atomics.
- Interrupt flag races: check-pending then clear leaves a window where a new event is
  cleared unread; follow the RM's read-then-clear sequence per peripheral →
  c-microcontroller-fundamentals.

## DMA setup pattern
```c
/* double-buffered ADC scan: 2 half-buffers, TC + HT interrupts */
LL_DMA_ConfigTransfer(DMA1, LL_DMA_CHANNEL_1,
    LL_DMA_DIRECTION_PERIPH_TO_MEMORY | LL_DMA_MODE_CIRCULAR |
    LL_DMA_PERIPH_NOINCREMENT | LL_DMA_MEMORY_INCREMENT |
    LL_DMA_PDATAALIGN_HALFWORD | LL_DMA_MDATAALIGN_HALFWORD |
    LL_DMA_PRIORITY_HIGH);
LL_DMA_SetDataLength(DMA1, LL_DMA_CHANNEL_1, N);
/* half-transfer ISR: process first half while second fills (and vice versa) */
```
- Buffer lifetime: the destination must outlive the transfer — static buffers or refcounted
  pool → c-memory-constrained-programming; freeing a buffer a DMA still targets is the
  embedded use-after-free.
- Circular mode + double buffer gives gapless capture; processing must finish within one
  half-period or data tears — measure and add a overrun counter.
- Peripheral FIFO/DMA handshaking (UART FIFO triggers, ADC DMA requests) must be sized so
  the DMA, not the CPU, drains at rate → c-peripheral-drivers.
- Cache policy per buffer: MPU-mark DMA regions non-cacheable (simplest correct default on
  M7), or clean/invalidate with aligned addresses and sizes (in-cache line ops are
  alignment-sensitive).

## Rules
- Never do protocol parsing, flash writes, or math in an ISR; set work and exit.
- Never clear a flag after the work that depends on it; follow the RM sequence.
- Never share multi-word state without a ring, atomic publish, or masked section.
- Never `__disable_irq()` around anything longer than a handful of instructions; prefer
  BASEPRI masking → c-bare-metal-scheduling for the budget.
- Never hand a cacheable buffer to DMA without the documented coherency policy.
- Always count ISR overruns/overflows and expose the counters to diagnostics.

## Done when
- Worst-case ISR load and per-ISR times measured (GPIO + logic analyzer) and fit the
  scheduling budget → c-bare-metal-scheduling.
- DMA stress (max rate, 24 h) with checksums shows zero loss/tear; overrun counters zero.
- Cache coherency policy is documented per buffer and enforced in code review.
- Race audit table exists for every ISR/DMA↔loop shared object (writer, reader, publish).
- Priority map documented; no ISR exceeds its time budget in measurement.
