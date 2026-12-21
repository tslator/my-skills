# MicroPython authoring reference

Technical source material for developing an agent skill that writes MicroPython. This is a reference for the skill author, not the skill itself. It covers language and runtime behavior, hardware APIs, and mistakes that can produce code that looks plausible but fails on a device.

## 1. The target firmware determines what works

MicroPython is a Python implementation, not a small installation of CPython. Many standard-library names are familiar, but individual functions, keyword arguments, exception behavior, and return values can differ. Syntax support also changes with releases. A CPython import or test passing does not establish MicroPython compatibility. CircuitPython is a separate implementation; its hardware libraries are not interchangeable with MicroPython’s `machine` APIs.

Distinguish the **port**, the **board and revision**, and the **firmware release or custom build**. A port can support an API that a particular board build omits, and two boards on the same port can expose different pin assignments or peripheral instances. Use the official docs for the installed release, the port quick reference, and the board pinout or schematic. The `latest` docs track development and can describe unreleased features.

At the REPL, `sys.implementation` identifies the runtime and version, `os.uname()` can provide board/build clues where present, and `help('modules')` can list modules on supported ports. Try the exact import and operation when availability is uncertain; discovering a name does not establish that every argument or mode works. If the target is unspecified, keep examples hardware-neutral and leave pin IDs, bus IDs, and target-only keyword arguments explicitly unresolved.

Use documented canonical imports such as `time`, `struct`, and `asyncio` for the target release. Do not assume legacy `u`-prefixed names will exist on every build. Check for filesystem modules that shadow extensible built-ins if an import resolves unexpectedly. A dependency should explicitly support MicroPython: desktop CPython wheels and native extension modules do not run on the device merely because installation on the host succeeded.

## 2. Heap, allocation, and binary data

- **Allocation is about peak demand, not just steady state.** Importing `.py` source compiles it on the device. An import can therefore run out of heap even if the program would otherwise fit. A compatible `.mpy` avoids compiling its source on the device but does not eliminate runtime allocation. Match the `.mpy` format and relevant flags to the firmware; native `.mpy` code also has target-architecture constraints. A renamed CPython `.pyc` is not an `.mpy` file.
- **Free bytes are not a contiguous allocation guarantee.** `gc.mem_free()` and `gc.mem_alloc()` report on the MicroPython heap where available, not total hardware RAM or the largest available block. Fragmentation and transient allocations can cause `MemoryError` despite seemingly adequate free space. `gc.collect()` recovers unreachable objects, not objects still referenced, and can introduce a pause. Measure with the expected workload, not only immediately after boot.
- **Watch temporary objects.** Byte slicing, concatenation, `bytes(buf)`, string formatting, and list growth can allocate. Reuse `bytearray` buffers in hot paths and use documented buffer-taking calls such as `readinto` and `struct.pack_into` where supported. A `memoryview` avoids copying the underlying bytes, but constructing or slicing the view can itself allocate. A live view also keeps the underlying object alive; do not resize the backing buffer while using a view.
- **Separate text from bytes.** Encode or decode explicitly at text boundaries. Specify the protocol’s byte order, widths, and signedness rather than relying on native `struct` layout. Check that the target implements the format codes you use. Do not parse more bytes than the operation actually returned: the remainder of a reused buffer may still hold data from an earlier transaction.
- **Numeric behavior matters.** Float support and precision are build-dependent. Integers that no longer fit the runtime’s immediate representation can require heap allocation on builds with long-integer support. Do not assume arithmetic is allocation-free just because the operands are integers. Check numeric range and units at hardware and protocol boundaries.

## 3. Time and concurrent execution

### Elapsed time, deadlines, and jitter

Use `time.ticks_ms()` or `time.ticks_us()` for elapsed time; use `time.ticks_diff(new, old)` and `time.ticks_add(base, delta)` for arithmetic on tick values. Tick counters wrap. Direct subtraction and tests such as `now >= deadline` eventually break across rollover. A wrap-safe difference is unambiguous only within half the tick period; keep deadlines and intervals between observations inside that range. Do not mix milliseconds and microseconds or confuse a monotonic tick counter with RTC or wall-clock time. If using `time.time()` for timestamps, verify the port’s epoch and whether the RTC has been set.

```python
import time

start = time.ticks_ms()
deadline = time.ticks_add(start, 250)
# True when due or overdue, assuming the half-period rule holds.
expired = time.ticks_diff(time.ticks_ms(), deadline) >= 0
```

A requested sleep or timer interval is not proof of an exact edge or callback time. Interpreter work, garbage collection, interrupts, and contention affect latency. Measure timing and jitter on the board under the expected workload. Use hardware timing facilities when the required precision exceeds what Python execution provides; confirm which facilities the target exposes.

### Hard IRQs, soft callbacks, and `asyncio`

- **Confirm callback context.** Check the API’s callback signature, whether `hard` is supported, and the default for the target. In a hard IRQ the heap is locked: avoid allocation, blocking calls, `print`, file/network I/O, float arithmetic, and unbounded integer growth. Even fetching a bound method to pass as a callable can allocate; obtain that reference before enabling the IRQ. Allocate `micropython.alloc_emergency_exception_buf(...)` in normal execution when supported so hard-IRQ exceptions can be diagnosed.
- **One line of Python is not necessarily atomic.** A read-modify-write such as `count += 1` can lose an update. Reading several fields can produce an inconsistent snapshot. Where the port’s IRQ masking is appropriate, keep the protected section brief and restore the exact previous state returned by `machine.disable_irq()` with `machine.enable_irq(state)`. This is not a general cross-core or thread lock.
- **Deferred execution still has limits.** `micropython.schedule(callback, arg)` can defer execution until allocation is allowed; the queue is finite and a full queue raises `RuntimeError`. It does not guarantee a deadline or make arbitrary shared-state operations safe. A Boolean notification can represent several events as one; do not treat it as a counter.
- **`asyncio` is cooperative.** CPU-bound code, blocking reads, and `time.sleep_ms()` block other tasks when executed on the event-loop thread. `await asyncio.sleep_ms(...)` yields; it does not guarantee exact resumption time. Where available, `asyncio.ThreadSafeFlag` is the IRQ-to-coroutine signaling primitive; a flag can coalesce events and supports one waiting task. Do not set a normal `asyncio.Event` or create/cancel tasks from an IRQ, including from a callback deferred using `micropython.schedule`.

## 4. Hardware APIs and electrical gotchas

Use the board schematic and peripheral datasheet alongside the MicroPython API docs. A valid constructor call does not prove the wiring, voltage levels, pin mux, or timing is correct. An integer passed to `Pin` is not necessarily a physical header position. Check for pins reserved by flash, USB, boot strapping, or other onboard functions.

| Interface | What to check before relying on the code |
| --- | --- |
| GPIO | Pin identifier, direction, active level, pull configuration, voltage tolerance, and reset state. An open-drain output usually needs an external pull-up; internal pulls are not a substitute for verifying the circuit. If startup transitions matter, verify whether the port supports setting the initial value in the constructor and measure the pin through reset and initialization. |
| I²C | Bus ID, allowed SCL/SDA pins, pull-ups, bus voltage and speed. Ordinary device addresses passed to MicroPython are unshifted 7-bit addresses; a datasheet may instead print shifted read/write address bytes. An ACK from `scan()` does not identify the device or validate its register protocol. Check register address width and repeated-start requirements; do not assume every device fits `readfrom_mem` semantics. |
| SPI | Bus and pin routing, polarity, phase, bit order, baud rate, word size, and chip-select timing. Verify who drives chip select; it may need to stay asserted across several calls. SPI receives while transmitting, and reads need clock pulses; check dummy bytes and the peripheral’s command framing. |
| UART | Correct pins, shared ground, signaling level, baud rate, framing, flow control, and timeout units. A read may return a partial frame or no data; a write result may not mean the last bit has reached the wire. Check whether that UART also carries the REPL. |
| ADC | Supported input range, attenuation/reference options, resolution, and calibration for the exact target. Where provided, `read_u16()` returns a scaled raw value, not proof of 16-bit hardware resolution or a voltage reading. Verify safe input voltage separately from the measurable range. |
| PWM | Supported frequency and duty interfaces, units, and resolution. On ports supporting both, `duty_u16` uses a scaled ratio and `duty_ns` uses pulse width. Outputs can share a hardware generator, so changing one channel’s frequency may affect another. Verify the actual waveform. |
| Timers and watchdog | Hardware versus virtual timer support, timer IDs, IRQ context, and cleanup behavior vary. An active callback may survive a return to the REPL. Where a watchdog cannot be stopped once started, assume the timeout remains in force and verify behavior during long blocking operations and debugging. |

Peripheral failures often surface as `OSError`, but errno values and meanings are not universally interchangeable across ports or drivers. Preserve the original error and the operation that failed. For reads, distinguish an exception, an empty result, `None`, and a short count using the specific API’s contract; they are not interchangeable.

## 5. Boot, storage, and the REPL

- **Understand what ran.** On typical microcontroller builds, `boot.py` runs early and should exit; `main.py` normally runs afterward. The reset sequence and exceptions to it matter: for example, a soft reset initiated from raw REPL skips `main.py`. Running a snippet with `mpremote` therefore does not prove that the same code runs on normal boot. Use the appropriate reset path and check startup on the actual device.
- **Soft reset is not a power cycle.** It clears interpreter state, but hardware, network state, and attached devices need not behave as they do after power removal. When the distinction matters, observe the board from both starting conditions. Explicitly stop timers, remove callbacks, and release peripherals through their documented APIs where available before assuming a return to the REPL cleaned up the hardware.
- **Keep host and device files separate.** Inspect on-device paths, mounts, and `sys.path` rather than assuming a desktop filesystem layout. An import can resolve to firmware, frozen code, or a device file. An already imported module can remain cached even after its source file changes; check in a fresh interpreter when diagnosing stale behavior.
- **Closing a file is not a power-loss guarantee.** A context manager closes the file; flushing and close do not make arbitrary updates atomic or immune to sudden power loss. Filesystem behavior depends on the port, filesystem, and storage medium. Repeated writes to onboard flash also have wear implications.
- **Inspect before making changes.** The REPL is useful for a small import, pin, or bus check. Be aware that tools can trigger a soft reset or claim the serial console. Verify that you are looking at the intended board and that boot files or active peripherals will not interfere with the check.

## 6. Networking and streams, when the build supports them

Confirm that `network`, `socket`, `ssl`, and the required options exist. Link association, IP configuration, DNS, TCP, and TLS are distinct steps; success at one does not prove the next. Set or verify timeouts and check the actual blocking behavior of DNS, connection, reads, and TLS handshakes. A stream can return fewer bytes than requested, and timeout, nonblocking, and end-of-stream behavior depends on the API. Do not assume CPython socket methods, `select` options, or SSL defaults match this firmware. For authenticated TLS, verify certificate validation, trust configuration, hostname handling, and a valid clock where needed; a completed handshake alone is not proof that the peer was authenticated.

## Before calling code compatible with a target

- Identify the board, port, firmware build, and any unresolved assumptions.
- Check the exact imports, arguments, callback context, and return values against the matching docs or device.
- Verify the hardware mapping, electrical constraints, units, and behavior during initialization and reset.
- Exercise relevant failure cases on the target: missing device, short read, timeout, tick rollover, IRQ bursts, and low heap as applicable. A host run can check ordinary logic but not prove hardware behavior or embedded timing.
- Distinguish **documented**, **observed on the target**, and **unverified**. Do not report a hardware check as passed unless it was actually performed.

## Official references

- [Language and implementation index](https://docs.micropython.org/en/latest/reference/index.html) — reset and boot, REPL, `mpremote`, `.mpy`, filesystems, and links to port quick references and CPython differences. Select the installed firmware release in the version picker.
- [MicroPython library index, v1.29.0](https://docs.micropython.org/en/v1.29.0/library/index.html) — library availability and API reference; select another version if the target differs.
- [Writing interrupt handlers, v1.29.0](https://docs.micropython.org/en/v1.29.0/reference/isr_rules.html) — heap restrictions, scheduled callbacks, shared state, and `asyncio` signaling.
