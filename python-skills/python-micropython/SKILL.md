---
name: python-micropython
description: Use when writing or reviewing MicroPython application code for microcontrollers. Covers target identification, release-specific Python compatibility, dependencies, heap and allocation, binary buffers, and numeric behavior. Not for peripheral hardware APIs (see python-micropython-peripherals), IRQ and asyncio execution (see python-micropython-concurrency), flashing and device lifecycle (see python-micropython-device-workflow), on-target verification (see python-micropython-testing), or networking (see python-micropython-networking).
---

# MicroPython

## Scope
In: target-aware MicroPython language and runtime guidance, compatibility checking,
dependencies, allocation and garbage collection, text/bytes boundaries, protocol
buffers, and numeric behavior.
Out (see other skills): peripheral wiring and `machine` APIs →
python-micropython-peripherals; timing, IRQs and cooperative concurrency →
python-micropython-concurrency; flashing, REPL, boot and storage lifecycle →
python-micropython-device-workflow; host/device verification strategy →
python-micropython-testing; network, socket and TLS behavior →
python-micropython-networking.
CircuitPython is a separate implementation and is outside this skill.

## Workflow
1. **Identify the target before choosing APIs**: record the MicroPython port,
   board/revision, firmware release or custom-build identity, and any unknowns.
   If no target is given, keep examples hardware-neutral and mark pin IDs, bus
   IDs and port-only arguments unresolved.
2. **Consult the matching implementation**: use official documentation for the
   installed release plus the port quick reference. Prefer the board pinout or
   schematic for board-specific facts; `latest` docs can describe unreleased
   behavior. Treat CPython behavior and a host test as non-evidence of target
   compatibility.
3. **Inspect availability on the device when possible**: use
   `sys.implementation`, `os.uname()` where supported, and `help('modules')`.
   Test the exact import, operation and argument mode; finding a module name
   does not prove every member is present.
4. **Bound runtime cost**: identify import-time compilation, peak heap demand,
   hot-path temporary objects, buffer lifetime and numeric representation.
   Design around reuse and measured workload, not boot-time free bytes.
5. **Route specialized behavior**: use the appropriate MicroPython owner for
   peripheral, execution-context, lifecycle, verification or networking work.
6. **Verify and report evidence**: run target-relevant checks where hardware and
   firmware are available. Label conclusions as documented, observed on the
   target, or unverified; never turn a host pass into a device claim.

## Release and dependency compatibility
- MicroPython is an implementation of Python, not a reduced installation of
  CPython. Syntax, imports, function signatures, exceptions and return values
  can differ by release and port.
- Prefer documented canonical imports for the target release. Do not assume
  every build still provides legacy `u`-prefixed module names.
- A desktop wheel or native extension is not usable merely because the host
  installs it. Require an explicit MicroPython-compatible pure-Python package,
  compatible `.mpy`, or a target-supported frozen module.
- An `.mpy` must match the firmware format and relevant flags; native `.mpy`
  also has architecture constraints. A renamed CPython `.pyc` is not an `.mpy`.
- Check device filesystems and `sys.path` if an import resolves unexpectedly:
  a device module can shadow an extensible built-in.

## Heap, buffers, and bytes
- Importing `.py` source can compile on-device and fail at peak heap even when
  the resulting program would otherwise fit. A compatible `.mpy` reduces
  import-time compilation but does not remove runtime allocation.
- `gc.mem_free()` and `gc.mem_alloc()` describe the MicroPython heap where
  available, not all RAM or the largest contiguous block. `gc.collect()`
  releases only unreachable objects and can pause execution.
- Avoid unnecessary slices, concatenation, `bytes(buffer)` conversions, string
  formatting and list growth in hot paths. Reuse preallocated `bytearray`
  buffers and use `readinto` or `struct.pack_into` only where the target
  documents them.
- A `memoryview` can avoid copying, but constructing or slicing it may allocate;
  it also keeps its backing object alive. Do not resize a backing buffer while
  a view is live.
- Encode and decode explicitly at text boundaries. State protocol byte order,
  widths and signedness; check the exact `struct` formats supported.
- Parse only bytes actually returned. Unfilled portions of a reused buffer may
  contain stale data.

## Numeric behavior
- Float availability and precision are build-dependent.
- Large integers may allocate on builds with long-integer support; arithmetic is
  not allocation-free merely because operands are integers.
- Verify ranges and units at protocol and hardware boundaries, including
  conversions whose host Python result is representable but the device result
  may not be.

## Rules
- Never describe MicroPython code as target-compatible from CPython success
  alone.
- Never omit the port/board/build assumptions when a result depends on them.
- Never assume full CPython stdlib behavior, desktop wheels, or native
  extensions on the device.
- Never treat displayed free bytes as a contiguous-memory guarantee.
- Never claim a hardware or timing check passed unless it ran on the named
  target.
- Route release-independent host logic to normal Python skills only after
  retaining the MicroPython target checks around the device boundary.

## Done when
- The target port, board/revision and firmware build are recorded, or every
  unresolved target assumption is explicit.
- Imports, syntax, arguments and return values are checked against the matching
  MicroPython release or marked unverified.
- Dependency artifacts and `.mpy` files are shown to match the target or are
  excluded.
- Peak heap, temporary allocation, byte/text boundaries and numeric range are
  reviewed for the workload.
- Specialized concerns are routed to the five MicroPython owner skills, and no
  hardware or device evidence is fabricated.
