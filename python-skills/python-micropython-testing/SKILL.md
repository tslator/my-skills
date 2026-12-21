---
name: python-micropython-testing
description: Use when verifying MicroPython behavior across host, firmware, simulator, and real-device boundaries. Covers test partitioning, fakes, target checks, hardware-in-the-loop, failure injection, and documented versus observed versus unverified evidence. Not for CPython-only unit-test design (see python-unit-testing), peripheral API design (see python-micropython-peripherals), or device flashing and lifecycle (see python-micropython-device-workflow).
---

# MicroPython Testing

## Scope
In: host/device test partitioning, hardware-boundary fakes, firmware checks,
on-target behavior, simulator limits, HIL, faults, and evidence classification.
Out (see other skills): CPython pytest structure → python-unit-testing;
peripheral API and electrical behavior → python-micropython-peripherals; flash,
REPL, boot and reset lifecycle → python-micropython-device-workflow; IRQ and
`asyncio` semantics → python-micropython-concurrency.

## Workflow
1. **State the acceptance claim and target**: identify the port, board/revision,
   firmware build and behavior to prove. Separate ordinary application logic
   from target compatibility, timing, electrical, storage and network claims.
2. **Partition tests by evidence level**: run pure logic on the host, API
   availability on exact firmware, and hardware-dependent behavior on device.
   Do not use either layer to prove the other.
3. **Fake at an intentional seam**: replace the hardware adapter or transport,
   not incidental internals. Model short reads, `None`, empty results and
   exceptions without claiming the fake validates real hardware.
4. **Select target checks from the change**: import the exact modules, call the
   exact APIs and arguments, exercise the expected return contracts, and inspect
   target-specific startup and cleanup. Mark unavailable target checks
   unverified rather than manufacturing a pass.
5. **Use simulation honestly**: record what the model implements and what it
   abstracts. Do not claim timing, analog, radio, power, electrical, flash
   reliability or interrupt behavior from a model that does not reproduce it.
6. **Inject relevant failures**: choose from the catalog below, make the
   expected result observable, and verify recovery or reporting without relying
   on a human monitoring a serial terminal for every run.
7. **Report evidence by strength**: label each conclusion as documented,
   observed on the target, or unverified. Include the exact target and the
   command/test path; "host suite green" is not shorthand for "compatible."

## Host tests
- Keep parsing, state transitions, thresholds and policy in modules that do
  not import `machine` directly. Generic test layout, parametrization and
  coverage belong to python-unit-testing.
- A fake hardware boundary is useful for deterministic state and error tests.
  Give it the real API's distinct outcomes: exception, `None`, empty result,
  short count and successful bytes.
- Do not validate a fake's implementation quirks as device facts. Assert the
  application contract and separately retain target checks for the adapter.
- Use virtual time for host algorithm tests. For target tick semantics, execute
  wrap and deadline cases on the firmware where possible because host
  `monotonic()` behavior does not establish MicroPython tick compatibility.
- CPython's package environment can differ in syntax, numeric precision,
  imports and allocation. A passing host suite is a necessary logic check only
  when the change has pure logic, not a complete compatibility result.

## Target and hardware checks
- Confirm `sys.implementation` and, where available, `os.uname()` or other
  build clues before attributing a result to a release or port.
- Check the exact import and call shape; discovering a module does not prove
  that every keyword, mode or return value exists.
- Run normal boot separately from snippet/REPL execution and a full power cycle
  when startup is in scope; use python-micropython-device-workflow.
- Observe electrical and protocol behavior with the tools appropriate to the
  claim: wiring checks, loopback, bus scan, logic analyzer or oscilloscope.
  A constructor call or bus `scan()` success is not the full validation.
- For timing, IRQ and cooperative concurrency, measure under expected
  workload; allocation and garbage collection can change jitter. Route
  implementation choices to python-micropython-concurrency.

## Failure and stress catalog
Choose cases relevant to the changed path rather than claiming all apply:

| Area | Minimum candidates |
| --- | --- |
| Peripherals | missing device, no ACK, short/partial read, timeout, incorrect framing, write result without completed wire operation |
| Time/concurrency | tick rollover, half-period crossing, IRQ burst, schedule queue pressure, blocking event-loop work, callback during cleanup |
| Heap/data | low peak heap, repeated imports, buffer reuse with stale tail, fragmented allocation, long-run collection behavior |
| Lifecycle/storage | normal boot, soft reset, power cycle, cached import, failed/corrupt write, interruption during persistent update |
| Networking | association, DNS, TCP, read timeout/EOF, short read, TLS validation or clock failure |

For a failure case, assert the externally meaningful result: explicit error,
bounded retry, safe state, diagnostic preservation, or recovery. A swallowed
exception or endless retry is not a success-shaped fallback.

## Evidence reporting
Report one row per claim when hardware scope matters:

| Claim | Evidence state | Target and test |
| --- | --- | --- |
| Parser accepts truncated frame | observed on host | CPython pytest, fake input |
| Driver handles NACK | documented | target release API plus test plan |
| Driver recovers from NACK | observed on target | exact board/build, probe scenario |

- **Documented** means the matching versioned source or target datasheet says
  it, but the implementation was not exercised.
- **Observed on the target** means the check ran against the named
  board/revision and firmware with a reproducible command or test.
- **Unverified** means hardware, model capability, target, or time was missing.
  State the gap and the next exact check; never upgrade it to a pass.

## Rules
- Never call a host-only or fake-based result target-compatible.
- Never accept simulator success as evidence for an unsupported model dimension.
- Never claim normal boot or power-cycle behavior from a REPL snippet.
- Never omit the target identity from an on-device result.
- Never report "passed" when a required peripheral, timing, storage or network
  check was unavailable.
- Prefer the smallest test layer that proves the claim, but escalate to the
  device whenever the claim includes firmware or hardware behavior.

## Done when
- Every acceptance claim is assigned to host, documented, simulator or
  target evidence, and the target identity is recorded where applicable.
- Relevant failure paths are injected or explicitly listed as unavailable and
  unverified.
- Host tests distinguish exceptions, `None`, empty results and short counts.
- Timing, boot/reset/power-cycle and electrical claims have target evidence or
  explicit unverified gaps.
- The report names the exact test or next action and does not overstate model,
  mock, or CPython evidence.
