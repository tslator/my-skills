---
name: python-micropython-peripherals
description: Use when accessing MicroPython microcontroller peripherals or wiring their electrical interfaces. Covers machine APIs, pin mapping, GPIO, I2C, SPI, UART, ADC, PWM, timers, watchdogs, datasheets, and protocol error contracts. Not for IRQ and asyncio execution (see python-micropython-concurrency), flashing and boot lifecycle (see python-micropython-device-workflow), or on-target verification strategy (see python-micropython-testing).
---

# MicroPython Peripherals

## Scope
In: target-specific `machine` APIs, board pin mapping, electrical constraints and
protocol setup for GPIO, I2C, SPI, UART, ADC, PWM, timers and watchdogs.
Out (see other skills): IRQ/allocation and shared-state execution →
python-micropython-concurrency; flashing, REPL, boot and cleanup lifecycle →
python-micropython-device-workflow; host/device verification and evidence →
python-micropython-testing.

## Workflow
1. **Identify the exact target**: record board/revision, port and firmware build.
   A port capability is not proof that this board or custom build exposes it.
2. **Consult three sources**: MicroPython API docs for the installed release,
   the port quick reference, and the board schematic plus each peripheral's
   datasheet. Resolve pin mux, voltage, timing, and reserved-pin constraints.
3. **Resolve every construction parameter**: pin IDs, bus/peripheral instance,
   allowed routing, rate, mode, framing, units, pull behavior, timeout and
   initialization state. Leave hardware-unknown placeholders explicit.
4. **Implement the smallest driver boundary**: keep hardware calls together,
   preserve the operation and original exception, and return protocol-specific
   outcomes without guessing from errno or an empty value.
5. **Check physical and protocol behavior**: a constructor or ACK is only a
   first check. Verify wiring, voltage, signal transition, frame bytes, short
   reads, timing and reset behavior → python-micropython-testing.
6. **Plan cleanup and concurrency**: release callbacks/peripherals through
   documented APIs and route callback context, masking and allocation to
   python-micropython-concurrency.

## GPIO
- A number passed to `Pin` is not necessarily a physical header position.
  Confirm board pin identifiers and pins reserved by flash, USB, boot straps
  or onboard peripherals.
- Verify direction, active level, pull configuration, voltage tolerance,
  reset state and startup transitions. Open-drain output normally needs an
  external pull-up; do not infer circuit correctness from an internal pull.
- If initialization glitches matter, check whether the constructor can set
  the initial output value and observe the pin through reset/startup.

## I2C
- Confirm bus ID, permitted SCL/SDA routing, pull-ups, voltage and speed.
- Ordinary device addresses passed to MicroPython are unshifted 7-bit
  addresses; a datasheet may show shifted read/write address bytes.
- A successful `scan()` ACK identifies a responding address, not the device or
  its register protocol. Verify chip ID, register width, register ordering
  and repeated-start requirements.
- Do not assume `readfrom_mem` covers every device; some require a distinct
  address phase or full transaction sequence.

## SPI and UART
- **SPI**: verify bus/pin routing, polarity, phase, bit order, baud, word size,
  dummy bytes and chip-select timing. Transfers are full-duplex: clocks and
  received bytes are present even when the caller only means to transmit.
  Confirm whether CS must stay asserted across multiple calls.
- **UART**: verify pins, common ground, signaling level, baud, framing, flow
  control, timeout units and whether the port is also the REPL. A read can be
  partial or return nothing. A completed `write` call does not alone prove the
  last bit reached the wire.

## ADC, PWM, timers, and watchdog
- **ADC**: verify safe input voltage separately from measurable range,
  attenuation/reference, calibration and actual resolution. Where available,
  `read_u16()` is scaled raw data, not proof of 16-bit hardware resolution or a
  voltage reading.
- **PWM**: verify supported frequency, unit and duty interface. `duty_u16`
  expresses a scaled ratio where supported; `duty_ns` expresses pulse width.
  Channels can share a generator, so one frequency change can affect another.
  Observe the waveform if timing matters.
- **Timers**: timer IDs, hardware versus virtual behavior, callback context
  and cleanup differ. An active callback can survive return to the REPL.
- **Watchdog**: verify whether the timer can be stopped after start and its
  effect during blocking operations or debugging. Do not universally mandate
  watchdog use without a failure/recovery policy for the target.

## Errors and operation contracts
- Peripheral failures may surface as `OSError`, but errno values and meanings
  are not portable across ports or drivers. Preserve the operation and original
  error; translate only where the target contract is established.
- Distinguish exception, `None`, empty result and short count. They are not
  interchangeable, especially with reused buffers whose unread bytes are
  stale.
- Do not use `assert` for field recovery or swallow a failed bus operation.
  Report the failure at the boundary that can preserve device context.

## Rules
- Never present an integer pin or bus ID as board-independent.
- Never accept a constructor, ACK or `scan()` result as end-to-end peripheral
  validation.
- Never interpret shifted I2C address bytes, ADC scaling or PWM duty units
  without checking the exact board and device docs.
- Never ignore partial reads, CS framing, stale buffer bytes, or voltage
  constraints.
- Never invent watchdog, timer, or callback cleanup guarantees across ports.
- Never move hard-IRQ/allocation policy into this skill; route it to
  python-micropython-concurrency.

## Done when
- Board/revision, port/build, pin/bus mapping and peripheral assumptions are
  recorded, or unresolved values remain explicit.
- API docs, port quick reference, schematic and device datasheet agree on the
  constructor and electrical/protocol constraints.
- Every read path distinguishes its exact error, empty and short outcomes.
- I2C address/transaction, SPI clock/CS, UART framing, ADC units, PWM sharing
  and timer/watchdog cleanup are reviewed where used.
- Target-specific wiring, waveform and protocol checks are observed or reported
  as unverified through python-micropython-testing.
