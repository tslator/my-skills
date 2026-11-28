---
name: c-embedded-debugging
description: Use when debugging a microcontroller target. Covers JTAG and SWD setup, OpenOCD and probe selection, GDB remote protocol, breakpoints and flash limitations, ITM and SWO trace, logic analyzer and protocol capture, post-mortem with core dumps or ring buffers. Not for host-side GDB workflow (see c-debugging), kernel tracing tools (see c-kernel-debugging-tracing), simulator setup (see c-embedded-testing).
---

# Embedded Debugging

## Scope
In: JTAG/SWD setup, probe selection and OpenOCD, GDB remote protocol, flash breakpoint
limits, ITM/SWO trace, logic-analyzer and protocol capture, post-mortem via core dumps
or ring-buffer logs.
Out (see other skills): host-side GDB technique → c-debugging, Linux kernel tracing →
c-kernel-debugging-tracing, simulator/QEMU/Renode setup → c-embedded-testing, board
bring-up order → c-embedded-project-setup.

## Workflow
1. **Fix the physical link first**: probe wiring (SWDIO/SWCLK/GND/VCC/nRST), target
   supply, and connector pinout documented in the repo → c-embedded-project-setup. "Probe
   not detected" is wiring, a low-power state, or the pins reused as GPIO far more often
   than a broken chip.
2. **Standardize on OpenOCD + `arm-none-eabi-gdb` (or probe-rs)**: one `openocd.cfg` per
   board in the repo; `make debug` launches OpenOCD + GDB with the right ELF; every
   developer debugs the same way → c-embedded-project-setup.
3. **Reproduce at the lowest honest level**: if a peripheral misbehaves, reproduce with a
   20-line test against the register sequence before trusting the driver stack →
   c-microcontroller-fundamentals; capture the bus with a logic analyzer in parallel —
   the waveform is the witness that never lies → c-peripheral-drivers.
4. **Respect flash debugging limits**: few hardware breakpoints, watchpoints scarce,
   flash may stall on erase while debugged, and some bugs vanish under a halt (timing,
   watchdog, comms timeouts). For those, switch from halt-style to trace-style tools
   below before bending the code to fit the debugger.
5. **Instrument for the un-debuggable field case**: ITM/SWO printf (cheap, µs overhead)
   or a RAM ring-buffer log + HardFault/watchdog dump that survives reset; the post-mortem
   readout is a GDB script or console command in the repo → c-embedded-testing for the
   harness.
6. **Verify the fix on hardware without the debugger attached** — a fix validated only
   while halted is not validated; then add the regression test that would have caught it →
   c-embedded-testing.

## Probe and OpenOCD setup
- Probe choice: ST-LINK/J-Link/DAPLink class probes all speak SWD; pick for speed, open
  source support (OpenOCD/probe-rs), and virtual COM over the same cable.
- `openocd.cfg` per board: interface + target + reset wiring; `openocd -f openocd.cfg
  -c "init; halt"` then `target extended-remote :3333` in GDB. Keep JTAG/SWD clock at
  1 MHz until bring-up is proven, then raise it → c-embedded-project-setup.
- Chip already in low-power or pins remapped: connect under reset (`reset_config
  srst_nogate` + hold nRST), or power-cycle while attaching; a device asleep with SWD
  pins gated otherwise looks dead. Read the IDCODE first: right chip, right silicon rev
  → c-microcontroller-fundamentals.

## GDB remote reality
```gdb
target extended-remote :3333
monitor reset halt
load
break hardfault_handler
continue
# after a fault: inspect the stacked frame
x/8wx $sp          # R0-R3,R12,LR,PC,xPSR — PC here is the faulting instruction
```
- Flash breakpoints: limited hardware breakpoints (2–4 typical); software breakpoints in
  flash don't work (no write) — use watchpoints for memory corruption instead of
  stepping. `monitor reset halt` + `load` beats attach-while-running for
  reproducibility; `hbreak` for flash code, `watch var` for "who wrote this".
- Timing-sensitive bugs: a halt makes watchdogs bite and radios drop → disable the
  watchdog in debug builds (compile-time switch), or debug via trace instead of halt.
- RTOS awareness: OpenOCD RTOS support or `pyocd` gives per-task stacks; without it,
  inspect task stacks manually via the RTOS's own watermark APIs → c-rtos-development.

## Trace and bus capture
- **ITM/SWO**: `ITM_SendChar` over the SWO pin at MBd rates — printf at µs overhead,
  no console port needed; decode with `itmdump`/OpenOCD telnet port. The right tool for
  "what happened in the 50 µs before it died" when halting destroys the scene.
- **Logic analyzer** (8–16 ch, ≥ 50 MSa/s): pin toggles around suspect code (GPIO
  toggle = timestamp), UART/SPI/I2C decoders for protocol arguments →
  c-embedded-fieldbus-serial for what the decoded frames should look like.
- **Core dumps / post-mortem**: on HardFault, write stacked registers + a small ring
  buffer of recent events to a noinit RAM section, then reset; readout via GDB or a
  console command after boot; the section attribute keeps startup from zeroing it →
  c-embedded-project-setup for linker placement.
- Watchdog-bite forensics: record reset source flags (RCC reset cause) + last ring-buffer
  entries every boot — "why did it reset?" becomes answerable in the field.

## Post-mortem discipline
- Every field report gets: firmware version + build hash (embedded in every log line),
  reset cause, ring-buffer dump, and the map/ELF archived per CI build for symbolizing →
  c-ci-cd.
- Symbolize offline: `addr2line -e app.elf 0x08003f1c` on the archived ELF — never ship
  symbols, never lose the build artifacts → c-release-and-versioning.
- Heisenbug triage order: (1) reproduce with analyzer, no debugger; (2) bisect by
  disabling features (build flags), not by code edits; (3) suspect clocks, stack
  overflow, and DMA/cache coherency before "compiler bugs" →
  c-memory-constrained-programming, c-embedded-interrupts-and-dma.
- Stack overflow signature: random faults at varying PCs, corrupted globals adjacent to
  the stack region — check the watermark pattern first → c-memory-constrained-programming.

## Rules
- Never conclude "hardware is fine" or "hardware is broken" without a register-level or
  waveform reproduction → c-microcontroller-fundamentals.
- Never debug timing bugs by halting alone; the halt changes the system — use trace or
  analyzer for those.
- Never ship without reset-cause logging and a post-mortem readout path; field bugs are
  debugged or they are guessed.
- Never leave the debug build's watchdog disabled as the release config; separate build
  variants explicitly.
- Always archive ELF + map per CI build so any field address is symbolizable →
  c-ci-cd, c-release-and-versioning.
- Always capture the bus when a protocol misbehaves; decode before theorizing →
  c-embedded-fieldbus-serial.

## Done when
- The bug is reproduced at register/waveform level, root cause stated, and the fix
  verified on hardware with the debugger detached.
- A regression test (host or HIL) exists that fails without the fix → c-embedded-testing.
- Post-mortem path (ring buffer + reset cause + symbolized addresses) demonstrated on a
  real fault injection (forced HardFault, forced watchdog bite).
- SWO/ITM or console trace available in the field build at acceptable overhead
  (measured) → c-low-power-design for budget.
- The board's `openocd.cfg` + attach recipe in the repo works for every developer on a
  clean clone → c-embedded-project-setup.
