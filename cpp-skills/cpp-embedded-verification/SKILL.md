---
name: cpp-embedded-verification
description: Use when combining host tests, target tests, simulation, and hardware-in-the-loop for C++ firmware. Covers host and target test split, QEMU and simulator strategies, HIL rigs, timing assertions, coverage on target, fault injection. Not for host unit test design (see cpp-unit-testing), sanitizer workflows (see cpp-sanitizers-and-dynamic-analysis), CI layout (see cpp-ci-cd).
---

# Embedded Verification

## Scope
In: host-versus-target test split criteria, QEMU and vendor-simulator strategy selection, hardware-in-the-loop rig design, on-target timing assertions, coverage measurement on target, fault-injection catalogs.
Out (see other skills): host unit test design → cpp-unit-testing, seam and double design → cpp-mocking-and-test-doubles, sanitizer builds and report interpretation → cpp-sanitizers-and-dynamic-analysis, pipeline layout → cpp-ci-cd, host coverage tooling → cpp-code-coverage, fuzz harnesses → cpp-fuzz-and-property-testing, the hardware seams host tests compile against → cpp-hardware-abstraction, worst-case timing analysis → cpp-real-time-execution, lifecycle hook semantics → cpp-firmware-lifecycle-and-power.

## Workflow
1. **Classify every behavior** with the split table. Default tier is host; promote a test only when the failure mode depends on registers, interrupts, timing, memory layout, or analog behavior.
2. **Build the host tier**: compile the firmware's own sources natively against hardware seams — same `.cpp` files, not copies. Seam design → cpp-hardware-abstraction, doubles → cpp-mocking-and-test-doubles.
3. **Add a simulation tier** for tests needing register and interrupt behavior without a board; pick the simulator from the strategy table.
4. **Add a target tier** for what cannot be simulated: analog, RF, real bus timing, power transitions. On-target tests report results over the existing log transport; keep the harness interrupt-aware.
5. **Instrument timing**: assert budgets in code with a cycle counter for cheap paths; use a GPIO toggle plus external analyzer when measurement would otherwise perturb the path. A timing test without a stated budget is decoration.
6. **Measure coverage on target** only for target-tier behavior; host-tier coverage → cpp-code-coverage. Instrumented builds never ship.
7. **Stand up one HIL rig per board variant**: programmable supply, debug probe, bus tap, logic analyzer, host runner. Anatomy below; rig config under version control.
8. **Add fault injection** from the catalog below. Every fault names its expected recovery before the test is written; a test that cannot name one is not written.
9. **Verify**: one command runs host and simulation tiers headless; HIL runs nightly; every field defect has a regression test in the lowest tier that could have caught it.

## Host/target split
| Behavior | Tier | Why |
|---|---|---|
| pure logic, protocol state machines, parsing | host | deterministic, fast, sanitizers reachable → cpp-sanitizers-and-dynamic-analysis |
| register sequences, ISR interaction, DMA lifetimes | simulator or target | needs a real peripheral model |
| timing bounds, priority inversion | target | simulated timing is not a bound |
| analog, RF, sleep current | target plus HIL | not modeled anywhere else |
| update or rollback across power loss | HIL | needs real flash and power control |

Decision rule: a test lives in the lowest tier that can observe the failure it guards. A bug caught on target that host could have caught is a tier-placement bug — move the test down, do not celebrate the target catch.

## Simulator strategy
| Option | Models | Use when | Fails at |
|---|---|---|---|
| QEMU (virt or board model) | CPU plus common peripherals | CI with no board licenses | vendor peripherals, timing |
| vendor instruction set / full simulator | cycle-approximate core | timing smoke checks | off-chip peripherals, analog |
| RTOS native simulator | OS abstraction only | RTOS logic without hardware → cpp-rtos-integration | any hardware behavior |

Rule: simulator timing is a smoke check, never a bound; bounds are measured on target.

## On-target timing assertions
```cpp
CYCLE_MARK(t0);                 // DWT cycle counter or equivalent
service_poll();
uint32_t us = cycles_to_us(CYCLE_READ() - t0);
TEST_ASSERT(us <= POLL_BUDGET_US);   // budget is a named constant from the spec
```
- Pin the clock tree before measuring; a path whose measurement changes its own timing (GPIO overhead, cache effects) gets a separate instrumented run.
- Assert against named budget constants, never against last-measured values; "expected 37 µs" rots with the next compiler release.
- On-target coverage: gcov-over-transport or counter-based instrumentation in a dedicated debug image; report only target-tier code and map gaps to new tests or written exclusions.

## HIL rig and fault injection
| Rig element | Purpose | Minimum capability |
|---|---|---|
| programmable supply | brownout and power-cycle tests | host-controlled voltage and on/off |
| debug probe | flashing, reset control, serial | scripted reflash of any image |
| bus tap | inject and capture one bus | CAN error frames / I2C clock stretch |
| logic analyzer | external timing truth | 4 channels, host-readable captures |

| Fault | Injection | Expected recovery |
|---|---|---|
| brownout mid-flash-write | cut supply during write | image validation rejects, rollback counter advances |
| flash bit flip | debugger corrupts config page | checksum fails, documented fallback defaults |
| bus error storm | continuous error frames | controller recovers, no deadlock, watchdog untouched |
| missed interrupt | mask the IRQ line | watchdog resets within window, state rebuilds on warm init |
| clock glitch | toggle clock mux | PLL re-lock check, drivers re-init |

## Rules
- Never duplicate firmware sources into the host test build; compile the same files behind seams so host passes mean something.
- Never place on target a test host could catch; target slots and rig time are the scarcest resources.
- Never accept simulator cycle counts as timing bounds.
- Never write a fault-injection test without a named expected recovery and a pass criterion.
- Prefer reporting on-target results over the existing log transport over adding a second channel.
- Prefer one versioned HIL rig config per board variant over manual bench verification.
- Never ship an image with coverage instrumentation or timing hooks enabled unless the hooks were budgeted in the footprint → cpp-resource-constrained-programming.

## Done when
- Every behavior in the test plan is assigned exactly one tier with a one-line justification, and no test exists in two tiers without a note.
- Host and simulation tiers run headless with exit codes in one command; pipeline wiring itself → cpp-ci-cd.
- Every timing assertion references a named budget constant, and at least one timed path is cross-checked with an external instrument.
- Every catalog fault has a passing recovery test on the HIL rig, or a written gap with an owner.
- On-target coverage is reported for target-tier code, and each gap maps to a new test or a documented exclusion.
