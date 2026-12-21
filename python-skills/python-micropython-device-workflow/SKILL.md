---
name: python-micropython-device-workflow
description: Use when selecting, flashing, deploying, booting, or diagnosing a MicroPython device. Covers board-specific firmware selection, cautious flashing, mpremote, REPL and file sync, boot.py/main.py, reset versus power cycle, on-device paths, storage, and cleanup. Not for peripheral configuration (see python-micropython-peripherals), network connection semantics (see python-micropython-networking), or verification strategy (see python-micropython-testing).
---

# MicroPython Device Workflow

## Scope
In: firmware and target selection, safe flashing, REPL and file transfer,
`boot.py`/`main.py`, reset and power-cycle distinctions, on-device filesystems,
module caching, storage cleanup, and evidence from device operations.
Out (see other skills): GPIO and peripheral setup →
python-micropython-peripherals; network stages, sockets and TLS →
python-micropython-networking; host/device verification and fault cases →
python-micropython-testing.

## Workflow
1. **Identify the exact target** before touching flash or storage: board and
   revision, chip, port, current firmware identity, serial/storage path, and
   whether the device is the only matching board. Record unknowns and stop
   rather than substituting a familiar board's procedure.
2. **Select firmware from evidence**: use the board manufacturer's current
   MicroPython instructions and the intended release. Determine whether a
   prebuilt image satisfies the needed modules and options before considering a
   custom build; CircuitPython images and tools are not interchangeable.
3. **Back up and authorize destructive work**: identify device files and
   configuration that flashing or erasure can lose. Obtain confirmation for
   flash writes and keep a known-good image plus recovery path available.
4. **Use the board's normal flash procedure**: copy the documented command,
   image, offset/drive, bootloader state and port for that target. Do not
   invent an ESP32-family offset or apply a UF2 workflow to a serial-flashed
   board. Never advertise a command as executed until the actual device result
   is known.
5. **Inspect, then deploy**: connect with the intended tool, verify the device
   and its paths, and sync only the required files. Prefer `mpremote` when it
   supports the port; inspect tool reset and serial-console behavior before
   assuming another session can use the device simultaneously.
6. **Exercise the correct startup path**: distinguish code run from a tool or
   raw REPL, a normal boot/ordinary reset, and a full power cycle. Verify the
   path whose behavior matters rather than using a convenient REPL run as a
   substitute.
7. **Clean up explicitly and report**: stop callbacks, timers and peripherals
   through documented APIs where available; inspect files and imports on a
   fresh interpreter. Report documented procedure, observed result and
   unverified steps separately.

## Firmware and flashing safety
- Prefer a prebuilt image for the supported board unless the application proves
  that a missing compile-time feature requires a custom build.
- A valid image or generic flashing tool does not prove the board, chip,
  address, bootloader mode, or serial path is correct. Confirm all of them with
  board-specific documentation immediately before writing.
- A full erase destroys installed MicroPython files and configuration. It is a
  recovery operation, not a routine install step: require explicit target
  confirmation, a backup decision, a known-good firmware image, and the
  current recovery instructions.
- Never silently retry by erasing after an ordinary write failure. Diagnose
  cable, port, permissions, bootloader mode and image identity first.
- Keep flashing commands in target-specific documentation; placeholders must
  remain visibly unresolved rather than looking ready to run.

## REPL, sync, and reset paths
- `mpremote run <file>` can trigger a soft reset and run a snippet without
  proving that normal startup executes `boot.py` and `main.py` the same way.
- On typical microcontroller builds, `boot.py` runs early and should exit;
  `main.py` normally runs afterward. Confirm port-specific exceptions,
  including raw-REPL reset behavior.
- A soft reset clears interpreter state; attached hardware, network state,
  timers and external devices need not return to their power-on state.
- A power cycle exercises reset domains and external hardware differently from
  a soft reset. Use a complete power cut when the acceptance criterion includes
  cold-start behavior.
- Tools can claim the serial console or reset the interpreter. Before a
  diagnostic, confirm that the intended board is connected and that startup
  files or active peripherals will not make the check unsafe or ambiguous.

## Files, imports, and storage
- Inspect on-device mounts, paths and `sys.path`; do not assume a host layout.
  Modules can resolve from frozen firmware, built-ins or device files.
- An imported module can remain cached after its source changes. Restart into a
  fresh interpreter before concluding a changed file was not deployed or that
  an old behavior is fixed.
- `with` cleanup or `close()` closes a handle; it does not make arbitrary
  updates atomic or power-loss safe. Select persistence semantics from the
  target filesystem and medium, and design records with the required recovery
  rule.
- Repeated writes to onboard flash have wear implications. Do not turn frequent
  telemetry or counters into unconditional per-sample file rewrites.
- Before returning to the REPL, stop timers, remove callbacks, and release
  peripherals through their documented APIs where possible. Do not assume
  interpreter exit alone cleans up hardware state.

## Rules
- Never run an erase or board flash without target confirmation and the
  board-specific procedure; never treat erase as the default install step.
- Never use a soft reset as evidence of power-cycle behavior.
- Never report an `mpremote` snippet run as normal-boot validation.
- Never assume host paths, imported source, or a newly copied file determine
  what a cached interpreter actually loaded.
- Never present close/flush as an arbitrary-update power-loss guarantee.
- Never invent a universal flash command, offset, boot mode, or device path.

## Done when
- Firmware, board/revision, port, chip and flash/storage target are recorded
  and matched to current board documentation.
- Any flash write or erase has explicit safeguards and recovery; unresolved
  commands remain placeholders.
- Deployment is checked in a fresh interpreter with the intended on-device
  paths and import source.
- Normal boot, soft reset and power cycle claims are separated, with the
  required path actually exercised or marked unverified.
- Timer/callback/peripheral cleanup and filesystem power-loss limitations are
  documented for the target, and test evidence is routed to
  python-micropython-testing.
