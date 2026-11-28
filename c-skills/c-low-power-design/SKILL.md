---
name: c-low-power-design
description: Use when firmware must meet a battery or power budget. Covers sleep and deep-sleep modes, wake sources and interrupt configuration before sleep, peripheral clock gating, measuring current draw, retention versus power-down, duty-cycling sensors and radios. Not for kernel runtime PM (see c-kernel-power-management-clocks), scheduling structure (see c-bare-metal-scheduling), size optimization (see c-memory-constrained-programming).
---

# Low-Power Design

## Scope
In: sleep/deep-sleep/standby modes, wake sources and pre-sleep IRQ setup, clock gating,
current measurement, RAM retention vs power-down, sensor/radio duty cycling, battery
budget math.
Out (see other skills): Linux runtime PM → c-kernel-power-management-clocks, loop/task
structure → c-bare-metal-scheduling and c-rtos-development, size work →
c-memory-constrained-programming, MCU clock tree mechanics → c-microcontroller-fundamentals.

## Workflow
1. **Do the budget math first**: (sensor energy + radio energy + MCU active + MCU sleep)
   × duty cycles vs battery capacity. Write it in the repo; every later argument ends with
   a line from this table. The MCU is usually NOT the dominant consumer — radios and
   sensors are.
2. **Measure the floor before optimizing**: power analyzer (or Joulescope/ppmu + shunt +
   scope) gives the current trace; identify every bump and who causes it. Never optimize
   blind — "sleep mode current" without a measurement is folklore.
3. **Design the sleep entry checklist**: stop peripherals you use (order matters), set
   unused GPIOs to their defined low-power state (analog input or output-low with no
   external load — a floating pin with a pull-through can draw µA), gate peripheral
   clocks, configure the wake IRQ **before** sleeping (a wake edge that arrives between
   check and WFI is lost unless the EXTI/IRQ is armed first), then `__WFI()`.
4. **Choose the mode per wake-latency need**: sleep (NVIC running, ns wake), deep-sleep
   (SRAM retained, PLL off, µs–ms wake), standby/power-down (RAM lost unless retained
   domain, boot-from-flash on wake → state must live in backup registers/FRAM →
   c-nvm-and-storage-embedded).
5. **Duty-cycle the big consumers**: power-gate sensors via load switch, batch readings,
   pre-warm the radio only around scheduled TX; align wake windows so all periodic work
   happens in one active burst (converged scheduling) instead of many small wakes.
6. **Verify**: current trace over a full duty cycle matches the budget table within
   margin; a 24 h trace shows no unexplained wake; battery model (mAh trace integration)
   predicts life → c-embedded-testing.

## Mode selection
| Mode | RAM | Wake source budget | Wake latency | Typical use |
|---|---|---|---|---|
| Sleep (clock off) | kept | any NVIC IRQ | < 1 µs | between 10 ms tasks |
| Deep-sleep | kept (or partial) | configured EXTI/RTC only | 10 µs–1 ms | idle between sensor bursts |
| Standby/power-down | lost (backup regs kept) | RTC alarm, pin reset | ms (reboot) | long idle, state in FRAM → c-nvm-and-storage-embedded |
| Off | lost | — | — | shipping mode (sewing detection) |

- Wake sources to audit explicitly: RTC alarm, EXTI pins, analog watchdogs, radio IRQ —
  every unused EXTI line armed on a floating pin is a phantom-wake generator →
  c-microcontroller-fundamentals.
- RTOS tickless idle maps to deep-sleep with the RTOS re-timing on wake →
  c-rtos-development; bare-metal computes next-deadline and sleeps to it →
  c-bare-metal-scheduling.

## The leak hunt (measured order)
1. **Debug hardware**: SWD/JTAG pins left in debug mode, ITM/SWO running, board's own LDO
   and regulator quiescent current — measure the bare board first → c-embedded-debugging.
2. **GPIO state**: pins driving external pull-ups backwards (output-high into a
   current-sinking device), unused inputs floating with pull-ups enabled.
3. **Peripheral clocks**: every enabled-but-unused peripheral clock (each is nA–µA);
   LSE/LSCSI, HSI left on after deep sleep entry.
4. **Pull-up/pull-down through external resistors**: a 10 k pull-up on a pin held opposite
   = 330 µA at 3.3 V — board-level, shows in the trace immediately.
5. **Flash and regulator modes**: voltage regulator in normal vs LP mode, flash not
   powered down in deep sleep (vendor bits), over-clocked CPU left at run frequency.
- Bisect with the trace: disable one subsystem at a time, watch the floor drop; the last
  change that moves the floor is your leak.

## Duty-cycling pattern
```c
for (;;) {
    power_sensor_on();                      /* load switch GPIO */
    sensor_warmup_ms(50);                   /* datasheet warm-up — do not skip */
    read_burst();                           /* batched reads */
    power_sensor_off();
    encode_and_queue();
    radio_wake(); tx_pending();             /* aligned window → c-constrained-network-protocols */
    enter_deep_sleep_until(next_slot);      /* RTC alarm armed before WFI */
}
```
- Warm-up and settle times come from datasheets; skipping them to save µA and re-reading
  garbage costs more → c-peripheral-drivers.
- Radio stacks (BLE, LoRa, WiFi) dominate: connection interval / RX-window design is
  where 10× lives → c-constrained-network-protocols.

## Rules
- Never enter sleep without arming the wake IRQ and clearing its pending flag first.
- Never leave unused GPIOs as inputs-with-pull-ups or outputs driving external loads.
- Never skip measured floors: board floor, then MCU floor, then firmware leaks.
- Never choose standby/power-down while relying on RAM state without a persistence plan →
  c-nvm-and-storage-embedded.
- Always budget and measure at the expected temperature range (batteries and leaks lie).
- Always keep a power-profile test in CI-on-HIL: trace vs budget table diff →
  c-embedded-testing.

## Done when
- Budget table exists and the measured average current over a full duty cycle meets it
  with ≥ 20 % margin.
- 24 h trace shows zero unexplained wakes (every bump maps to a scheduled event).
- Sleep-mode current matches datasheet spec within 20 % (leak hunt closed).
- Wake latency measured and meets the application deadline (radio window, sensor warm-up).
- Battery-life prediction from the trace matches a real runtime test on the shelf.
