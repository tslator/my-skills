---
name: c-microcontroller-fundamentals
description: Use when working close to MCU hardware. Covers memory maps and aliases, register access and volatile semantics, read-modify-write races, clocks and PLL configuration, reset and boot sequence, watchdogs, errata awareness. Not for peripheral driver design (see c-peripheral-drivers), interrupt handler structure (see c-embedded-interrupts-and-dma), linker script layout (see c-embedded-project-setup).
---

# Microcontroller Fundamentals

## Scope
In: memory maps and aliases, register access discipline, RMW races, clock tree and PLL,
reset/boot sequence, watchdogs, errata practice.
Out (see other skills): peripheral driver structure → c-peripheral-drivers, ISR/DMA design
→ c-embedded-interrupts-and-dma, linker/startup mechanics → c-embedded-project-setup,
critical-section primitives → c-embedded-interrupts-and-dma, size work →
c-memory-constrained-programming.

## Workflow
1. **Get the reference manual section open before touching a peripheral** — the datasheet
   is marketing, the reference manual (RM/TRM) is law, and the **errata sheet** lists
   which RM pages are lies. Check errata for every peripheral you use, first.
2. **Access registers through the CMSIS/vendor header** (`USART1->DR`), never raw
   addresses: headers encode volatile, bit positions, and survive a part variant change →
   c-peripheral-drivers.
3. **Treat every register read as an event**: some reads clear flags (SR registers), some
   reads latch a pair (ADC data). Read exactly as many times as the RM says — "just in
   case" re-reads corrupt state.
4. **Configure clocks explicitly and verify by measurement**: set PLL source/multipliers,
   check the lock flag, then confirm the actual frequency (MCO output, timer period
   measured on a scope/logic analyzer) — a wrong HSE crystal value silently mis-scales
   every baud rate and timer → c-embedded-testing.
5. **Feed the watchdog where it proves liveness**, not unconditionally: feed at the end of
   the main loop after real work → c-bare-metal-scheduling; configure early in boot.
6. **Verify**: after any clock/reset/watchdog change, re-run the bring-up checklist (boot,
   tick rate, UART baud) on hardware → c-embedded-debugging.

## Register access rules
- `volatile` is what the peripheral headers give you for free; hand-declared MMIO pointers
  must carry it too — a cached "read" of a status register is a compiler bug waiting →
  c-undefined-behavior-and-portability.
- **RMW races**: `PERIPH->CR |= BIT;` is read-modify-write. If an ISR also writes the same
  register, the main-loop RMW can clobber the ISR's change. Fixes: disable the IRQ around
  it, use bit-set/bit-clear registers when the part has them (BSRR, BSRR-like), or do the
  write only from one context → c-embedded-interrupts-and-dma.
- Some peripherals require unlock sequences (clock-gated peripherals: enable the RCC clock
  **before** touching their registers — a read of an unclocked peripheral hangs the bus on
  many parts).
- Memory aliases (flash vs ITCM vs alias SRAM regions) can differ in latency and
  coherency; use the address the TRM designates for code vs data.

## Clocks and reset
```c
/* typical PLL bring-up order (names vary by vendor) */
RCC->CR |= RCC_CR_HSEON;        while (!(RCC->CR & RCC_CR_HSERDY)) {}
RCC->PLLCFGR = PLLM(8) | PLLN(160) | PLLP(2) | PLLSRC_HSE;
RCC->CR |= RCC_CR_PLLON;        while (!(RCC->CR & RCC_CR_PLLRDY)) {}
FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_PRFTEN | LATENCY(4);  /* before the switch! */
RCC->CFGR |= RCC_CFGR_SW_PLL;   while ((RCC->CFGR & RCC_CFGR_SWS) != PLL) {}
```
- Flash wait-states **before** raising sysclk or you hard-fault mid-switch; every vendor
  has a table of latency vs frequency — use it.
- Every peripheral bus clock must be enabled before use; a hang on first register access
  is almost always a missing clock enable → c-embedded-project-setup.
- Know the reset domains: system reset vs peripheral reset vs backup domain (RTC registers
  live behind a backup-domain unlock and survive system reset).
- Boot pins (BOOT0/BOOT1, secure boot fuses) decide where execution starts — document the
  board's strapping in the repo → c-bootloaders-and-firmware-update.

## Watchdogs
- Independent watchdog (IWDG): runs off its own low-power clock, cannot be stopped once
  started on most parts — start it early, feed only on proven-liveness paths.
- Window watchdog (WWDG): feeding too early is also a reset — useful for timing bugs,
  painful when misused.
- Decide the reset-vs-interrupt policy: an early warning interrupt (where the IP supports
  it) lets you dump diagnostics before the bite → c-embedded-debugging (ring-buffer logs
  survive the reset).

## Errata practice
- Keep a per-chip `errata.md` in the repo: the errata IDs you hit, the workaround, and
  where it lives in code; link each workaround with a comment `/* ERRATUM_2_0042 */`.
- Silicon-revision matters: errata sheets are per-rev; record the rev your boards carry
  and check the sheet when a new board lot arrives.

## Rules
- Never touch a peripheral register before its bus clock is enabled.
- Never RMW a shared register without an atomic path (bit-band/BSR registers, or masked
  interrupts) → c-embedded-interrupts-and-dma.
- Never change the clock tree without setting flash latency first and verifying by
  measurement after.
- Never "re-read to be sure" a read-clears status register.
- Always check the errata sheet before and after a peripheral misbehaves; record findings.
- Always start the watchdog before trusting firmware to field conditions.

## Done when
- Measured sysclk (MCO/scope/timer) matches the intended frequency within tolerance.
- UART baud and timer periods verified against real time on hardware.
- Watchdog bites on a forced hang (test: infinite loop in main) and the device recovers.
- `errata.md` exists and every workaround in code cites an erratum ID.
- All register access goes through vendor headers (grep: no raw `*(uint32_t *)0x4...`).
