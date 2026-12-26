---
name: c-embedded-testing
description: Use when testing firmware that normally runs on hardware. Covers host-buildable code split and mocked HAL, unit tests on the host, simulators with QEMU and Renode, hardware-in-the-loop rigs and flashing automation, on-target test harnesses and logging, fault injection and power-cycle cycling. Not for host-only unit test design (see c-unit-testing), generic integration architecture (see c-integration-testing), JTAG debugging workflow (see c-embedded-debugging), safety test-case design (see c-safety-test-design).
---

# Embedded Testing

## Scope
In: host-buildable split and mocked HAL, host unit tests, QEMU/Renode simulation,
hardware-in-the-loop (HIL) rigs and flash automation, on-target test harnesses and
logging, fault injection and power-cycle cycling.
Out (see other skills): host-only unit test design → c-unit-testing, generic integration
architecture → c-integration-testing, JTAG/OpenOCD workflow → c-embedded-debugging,
CI pipeline mechanics → c-ci-cd.

## Workflow
1. **Build the testability pyramid on the code split you already have**: app logic
   compiles for host (`make host`) → unit-test it natively with the mock HAL →
   c-embedded-project-setup for the split, c-unit-testing for test design itself.
2. **Mock at the HAL seam, not below**: mocks record call sequences and inject errors
   (NACK, timeout, CRC fail) so error paths that are painful on real hardware become one
   test each → c-peripheral-drivers for the seam design; do not mock registers or the
   compiler will help you test nothing.
3. **Simulate what a simulator does honestly**: QEMU (virt, or a supported MCU model) and
   **Renode** (node networks, UART/SPI/GPIO-peripheral models, network topology) for
   protocol logic, boot flows, and multi-node interaction — never for timing, analog, or
   anything the model fakes → c-embedded-linux-integration for Linux-image boot tests in
   QEMU.
4. **Stand up a small HIL rig before you have ten boards**: one board per product
   variant, a programmable power supply or relay (power-cut control), a USB switch,
   OpenOCD/st-flash for flashing, a serial console capture → c-embedded-debugging for
   probe wiring. A Python runner that flashes, resets, drives the test, and reads the
   log is the whole product.
5. **Put fault injection in the rig, not in luck**: power-cut at random offsets across
   update and storage writes → c-bootloaders-and-firmware-update, c-nvm-and-storage-embedded;
   glitch a sensor line, unplug the radio mid-session, corrupt a byte on the wire →
   c-embedded-fieldbus-serial.
6. **Verify the tests themselves**: mutation-check a few (break the code, confirm the
   test fails), watch flake rates — a flaky HIL test gets ignored within a week, so
   quarantine and fix flakes like bugs → c-ci-cd for gating.

## Host tests (the wide base)
```c
/* tests/test_uart_protocol.c — compiled for host against mock_uart */
static void test_frames_survive_byte_garbling(void) {
    mock_uart_inject_garble(0.02, /*seed*/ 42);   /* deterministic fuzz */
    for (int i = 0; i < 1000; i++) tx_frame(make_frame(i));
    CHECK_EQ(rx_frames(), 1000);                  /* resync logic never loses */
}
```
- Deterministic seeds for every randomized test; a random failure you cannot reproduce
  is worse than no test → c-unit-testing.
- Tick/time control: the mock HAL owns a virtual clock the test advances explicitly —
  a 24 h soak runs in seconds on the host; never `sleep()` in host tests.
- Compile the same app sources with `-fsanitize=address,undefined` on host: catches the
  memory bugs that would be silent corruption on target → c-memory-constrained-programming.
- Coverage on the app layer (gcov/llvm-cov) with a floor per module; protocol parsers
  want near-100 % branch coverage — they face the worst inputs.

## Simulators
- **QEMU**: `qemu-system-arm -machine <board> -cpu <core> -kernel app.elf -serial stdio`
  for boot/startup/linker smoke tests and Linux-image boot tests (with `-append`/initrd);
  honest for CPU behavior, fiction for peripherals unless a device model exists.
- **Renode**: machine descriptions (`.repl`/`.resc`) model UART/SPI/GPIO/flash per node;
  script multi-node scenarios (gateway + sensors) and inject peripheral faults from the
  monitor — ideal for protocol and fleet-behavior tests before hardware exists.
- Rules of honesty: never claim timing, power, analog, or radio-propagation coverage from
  a simulator; every model gap (missing peripheral) is documented so nobody "passes" a
  test that tested nothing.
- Keep simulator scripts in the repo next to the firmware; a simulator config that drifts
  from the board description is a lying test → c-embedded-project-setup.

## HIL rig anatomy
| Piece | Job | Notes |
|---|---|---|
| Board under test | runs production image | flashed by runner each cycle |
| Programmable PSU / relay | power-cut, brownout, brown-in | wired to MCU supply, not USB |
| Debug probe (OpenOCD) | flash + core access | one per board → c-embedded-debugging |
| Console + analyzer capture | logs, UART/CAN traces | archived per run |
| Runner host | orchestrates flash → test → verdict | headless, in CI |
- On-target harness: a test build exposes a command shell or a `RUN_TEST <id>` console
  protocol; tests print TAP-ish lines the runner parses; production builds keep a ring
  buffer log instead → c-embedded-debugging.
- Nightly soak jobs: 24 h power-cycle loop (boot, self-check, sleep, cut), protocol
  flood, watchdog-bite verification → c-bootloaders-and-firmware-update for the update
  soak specifically.
- Track per-rig health (flash failures, serial dropouts) — rig faults masquerade as
  firmware bugs; a runner that retries silently hides them.

## Fault injection catalog (minimum)
- Power: cut mid-update, mid-flash-write, mid-radio-TX; slow brownout ramp if the PSU
  can; verify recovery + storage integrity each time → c-nvm-and-storage-embedded.
- Comms: byte corruption, frame loss, duplicate frames, dead peer, association mid-flow
  → c-embedded-fieldbus-serial, c-constrained-network-protocols.
- Sensors/inputs: stuck line, out-of-range value, sensor powered off — the driver must
  report, not crash → c-peripheral-drivers.
- Software: corrupt the settings record, fake a bad image signature, fill the storage →
  the failsafe paths must be exercised, not assumed → c-bootloaders-and-firmware-update.

## Rules
- Never test through the real hardware what a host test can cover; hardware time is the
  scarce resource — spend it on what only hardware knows.
- Never mock below the HAL seam (registers, RTOS internals); mock the seam you ship.
- Never accept a simulator pass for timing, power, or radio behavior.
- Never let a flaky HIL test stay in the gating set un-quarantined.
- Always archive logs/traces per HIL run; a verdict without artifacts is un-debuggable.
- Always keep `make host && make test` green as the pre-condition for HIL time →
  c-ci-cd.

## Done when
- Host suite (with ASan/UBSan) covers app logic and every protocol error path; coverage
  floor met and enforced in CI → c-ci-cd.
- Simulator scenarios (Renode/QEMU) cover boot flow and multi-node protocol behavior
  with model gaps documented.
- HIL rig flashes and tests a board unattended; nightly power-cycle + update soak runs
  ≥ 24 h with zero unrecovered failures.
- Fault-injection catalog executed with recorded artifacts; every recovery path proven
  on hardware at least once.
- Flake rate tracked and near zero; the team trusts the green light.
