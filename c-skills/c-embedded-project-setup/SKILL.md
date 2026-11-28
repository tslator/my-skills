---
name: c-embedded-project-setup
description: Use when starting a bare-metal or RTOS firmware project. Covers directory layout, startup code and vector table, linker script memory regions, CMSIS or vendor SDK integration, flashing and debug configuration, board bring-up and pinmux inventory, host-buildable code split. Not for generic cross-toolchain mechanics (see c-cross-compilation), MCU register fundamentals (see c-microcontroller-fundamentals), size budgets (see c-memory-constrained-programming).
---

# Embedded Project Setup

## Scope
In: firmware repo layout, startup/vector table, linker script regions, SDK/CMSIS
integration, flash/debug wiring, board bring-up and pin inventory, host-buildable split.
Out (see other skills): toolchain install and sysroots → c-cross-compilation, register and
clock semantics → c-microcontroller-fundamentals, size work →
c-memory-constrained-programming, scheduling structure → c-bare-metal-scheduling, RTOS
integration → c-rtos-development.

## Workflow
1. **Pin the toolchain and build entry first**: one compiler version, one `make`/`cmake`
   invocation documented in the README; firmware that builds "only on Dave's machine" is
   untestable → c-cross-compilation.
2. **Start from the vendor's proven startup path** (CMSIS device header + startup `.s` or
   vendor HAL init) rather than hand-writing vectors — then understand every line you keep;
   the vector table and reset handler are the one place copy-paste is correct.
3. **Write the linker script against the datasheet memory map**, not the eval board: flash
   regions (bootloader/app slots → c-bootloaders-and-firmware-update), RAM regions
   (stack top, heap or no heap), and section placement (`.data` LMA in flash, `.bss` zeroed,
   custom sections for fast code / non-initialized RAM).
4. **Do the board bring-up checklist in order**: power → clock/PLL lock → SWD/JTAG IDCODE →
   blink GPIO → UART console → SysTick/timer tick → watchdog → c-embedded-debugging for
   the probe side. Record the pinmux inventory as a table in the repo the day you touch
   each pin.
5. **Split host-buildable code from day one**: application logic in plain C with a thin
   HAL interface so `make host` compiles it against mocks → c-embedded-testing.
6. **Verify**: `make` produces `.elf/.bin/.hex` with a size report; `make flash` works on
   a clean clone; the console prints at boot; the map file shows code in the intended
   regions.

## Layout that scales
```
firmware/
├── app/            # portable C: logic, protocols, no registers
├── hal/            # thin HAL interface + per-board implementations
├── bsp/<board>/    # startup, linker.ld, board init, pinmux table
├── drivers/        # peripheral drivers against HAL → c-peripheral-drivers
├── Makefile        # targets: all, flash, debug, host, test, size
└── openocd.cfg     # probe + target config
```
- One board directory per product board; product code never includes vendor headers —
  only `hal/` and `bsp/` may → c-peripheral-drivers for the driver-side discipline.

## Startup and linker essentials
```c
__attribute__((section(".isr_vector")))
void (*const vectors[])(void) = {
    (void *)_estack, Reset_Handler, /* ... */ Default_Handler
};
void Reset_Handler(void) {
    /* .data copy from LMA, .bss zero, FPU enable (Cortex-M4F), then main() */
}
```
- Vector table entries must match the chip's IRQ numbering exactly — off-by-one shows up
  as "the wrong handler runs", never as a link error → c-microcontroller-fundamentals.
- Linker script must define the symbols startup uses (`_sidata`, `_sdata`, `_ebss`,
  `_estack`); stack top = RAM end (grows down); put a guard pattern region below the stack
  to catch overflow → c-memory-constrained-programming.
- External flash (QSPI) needs XIP or copy-to-RAM decided up front; cache and MPU settings
  for peripheral regions come from the TRM, not folklore → c-microcontroller-fundamentals.

## Flash and debug wiring
- `openocd.cfg`: `source [find interface/stlink.cfg]` + `target/st_stm32xxx.cfg` (or the
  vendor probe); `make flash` = `openocd -f openocd.cfg -c "program app.elf verify reset
  exit"`; keep JTAG speed conservative (1 MHz) until bring-up is proven.
- Record in the repo: probe type, connector pinout, supply voltage, any nRST/nTRST wiring —
  half of "probe not detected" is wiring or the chip in a low-power state →
  c-embedded-debugging.
- Flash algorithm/sector map goes in the repo too (or the .cfg): erasing the bootloader
  slot from a careless `make flash` is a classic project-setup bug →
  c-bootloaders-and-firmware-update.

## Rules
- Never let `app/` include vendor headers or touch registers; the HAL boundary is absolute.
- Never hand-write a vector table without diffing it against the datasheet IRQ list.
- Never hardcode flash/RAM sizes in code; they live in the linker script and one header.
- Never commit a board without the pinmux table and the flash/debug wiring notes.
- Always keep `make host` compiling the app layer — it is the testability contract →
  c-embedded-testing.
- Always print a size report (`arm-none-eabi-size`) on every build.

## Done when
- A clean clone + pinned toolchain builds and flashes with two documented commands.
- Boot console prints at a known baud; blink + tick + watchdog feed verified on hardware.
- The map file shows `.text`/`.data`/`.bss` in the intended regions and the size report is
  in CI → c-ci-cd.
- The pinmux table lists every used pin, function, and pull state.
- `make host` compiles the app layer with the mock HAL and runs at least one smoke test →
  c-embedded-testing.
