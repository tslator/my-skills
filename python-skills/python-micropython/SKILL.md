---
name: python-micropython
description: Use when writing, flashing, or debugging MicroPython code on microcontroller-class devices. Covers CPython-vs-MicroPython differences, machine-module hardware access, firmware flashing and file sync (esptool, UF2, mpremote), host-side testing with mocked hardware, uasyncio-vs-superloop design, on-device reliability. Not for single-board Linux projects (see python-project-setup), device telemetry and log design (see python-logging-and-observability), host-side configuration systems (see python-configuration-management), MQTT/broker messaging patterns (see python-messaging-and-events).
---

# MicroPython

## Scope
In: MicroPython code on microcontrollers — CPython differences, `machine` module hardware access, firmware flashing and file sync, on-device vs host-side testing, uasyncio/concurrency design, watchdog/sleep/recovery, on-device Wi-Fi and socket setup.
Out (see other skills): single-board Linux (Raspberry Pi OS etc.) projects → python-project-setup; device telemetry, log and metrics design → python-logging-and-observability; host-side configuration systems → python-configuration-management; MQTT/broker messaging patterns → python-messaging-and-events.

## Workflow
1. **Pick the runtime.** Use the decision table below; MicroPython is for microcontroller-class targets only.
2. **Flash firmware.** Start from a prebuilt firmware image and the board manufacturer's current flashing instructions (custom esp-idf builds are out of scope). Confirm the exact board, chip, port, image, flash offset, and power state first. For an ESP32-family board, prefer the normal write command documented for that image, for example `esptool.py --chip <chip> --port <port> write_flash 0x1000 firmware.bin`; use the board-specific offset, and use erase-flash only as an explicit recovery operation after the stock write fails or the documentation requires it. Back up files and configuration that can be lost, and keep a known-good image plus the recovery instructions available before erasing. RP2 boards use their documented bootloader and UF2 drive rather than esptool.
3. **Set up the dev loop.** Use `mpremote` (preferred) for sync, run, and REPL: `mpremote run main.py`, `mpremote fs cp lib/ :lib`. Editor workflow: VS Code with a MicroPython extension over mpremote, not Thonny. Structure code as `boot.py` (once at power-on) and `main.py` (application loop).
4. **Access hardware through `machine`.** Keep every hardware touch behind a thin driver module so it can be mocked on the host.
5. **Test on the host first.** Run all logic under CPython + pytest with a mocked `machine` module; put code on the device only for smoke tests.
6. **Harden for the device.** Add watchdog, exception recovery, and power management per the reliability section.
7. **Verify**: host test suite green; device runs `main.py` from a cold boot unattended; a forced exception recovers without a manual reset.

## Choosing the runtime
| Situation | Choice |
|---|---|
| Microcontroller (ESP32/ESP8266, RP2, pyboard), Python is fine | MicroPython |
| Same class of board, beginner-oriented driver ecosystem, heavy library needs | CircuitPython (decision branch, not a separate skill: same workflow here, swap flashing to UF2/CIRCUITPY drive and `machine` for `board`/`digitalio`) |
| Needs full CPython, OS processes, or real networking stack | Single-board Linux → python-project-setup |
| Hard real-time, tight memory, or bare-metal performance | Leave Python for C/C++/Rust |

Criteria, in order: hardware capability (RAM/flash), library ecosystem need, team skill. Do not pick MicroPython just because the board is small if the required library is CPython-only.

## Firmware and dev loop
- Assume **prebuilt firmware**; rebuild custom images only when a driver is missing from the stock build. A full flash erase destroys installed MicroPython files and configuration, so it is never a routine install step: confirm the target and backup path, then erase and restore only from the board's official recovery procedure.
- Prefer `mpremote` for everything (sync, exec, REPL, pip-style installs); fall back to `rshell` only where mpremote can't reach the port.
- `boot.py` runs once at power-on (network bring-up, host-detection); `main.py` is the application. Keep both tiny and import from a `lib/` package so logic is testable off-device.
- Debug with `mpremote repl` plus `print`/`sys.print_exception`; there is no pdb on device.

## Hardware access and dependencies
- Use `machine.Pin`, `machine.I2C`, `machine.SPI`, `machine.UART`, `machine.PWM`, `machine.ADC`, and `Pin.irq()` for interrupts; record pin assignments per board in one constants module (board-specific examples: ESP32 GP pins, RP2 GP pins).
- Dependencies under flash/RAM limits, in order of preference: `mip` package install for pure-Python packages; manual vendoring of a single module when only one function is needed; frozen modules compiled into firmware only for code on a hot path or when flash is otherwise idle.
- Never assume the full CPython stdlib: `uos`/`utime`/`ujson`-style subsets apply; check the MicroPython compatibility table before using a stdlib module.

## Testing strategy
Default policy: **logic runs under host CPython + pytest with a mocked `machine` module; on-device runs are smoke tests only.**
```python
# tests/conftest.py — inject a fake before importing device code
import sys, types
machine = types.ModuleType("machine")
machine.Pin = lambda *a, **k: None
sys.modules.setdefault("machine", machine)
```
Structure code so pure logic (parsing, state machines, thresholds) imports nothing from `machine`; only driver modules do. On-device smoke test: cold boot, confirm `main.py` reaches its steady-state loop and heartbeat within N seconds.

## Concurrency and reliability
- **uasyncio vs superloop:** choose `uasyncio` when tasks must await I/O independently (network + sensors); choose a superloop/poll design (one loop, non-blocking polls, `utime.ticks_ms` scheduling) when the workload is periodic sampling — it is simpler and cheaper to debug.
- Enable the hardware watchdog (`machine.WDT`) and kick it in the main loop; a hung loop must reset, not hang forever.
- Battery devices: use `machine.deepsleep()`/power modes and wake sources deliberately; anything kept in RAM is lost across sleep.
- Wrap `main.py` in a top-level `try/except Exception` with `sys.print_exception` and a timed restart — an unhandled exception must never require a human at the USB port.
- Wi-Fi and sockets on device: `network.WLAN(...)` connect plus plain `socket` use lives here; MQTT and broker patterns → python-messaging-and-events. Treat OTA updates as high-risk: dual-slot or proven bootloader only, never the first thing shipped.

## Rules
- Never assume the full CPython stdlib or threading on device; verify each module against MicroPython's subset.
- Never put business logic in `main.py` or step-style hardware calls that can't be mocked; hardware touches live in driver modules.
- Never ship without a watchdog and a top-level exception handler that restarts.
- Prefer `mpremote` over rshell/Thonny, and VS Code over Thonny, as the standard dev loop.
- Prefer host CPython + pytest for all logic tests; on-device runs are smoke tests, not the test suite.
- Never flash custom firmware as the default path; prebuilt images first. Never run flash erase without board-specific confirmation, a recoverable backup, a known-good firmware image, and the current board instructions.

## Done when
- Host pytest suite passes under CPython with a mocked `machine` module and no real hardware attached.
- Cold boot runs `main.py` to steady state; a forced exception recovers via the watchdog/handler without manual reset.
- Every `machine`/stdlib usage is verified against MicroPython's supported subset for the target board.
- README states the exact board, firmware image, normal flash command, and the one sync/test command; any erase command is isolated in a recovery section with confirmation, backup, and restore steps.
