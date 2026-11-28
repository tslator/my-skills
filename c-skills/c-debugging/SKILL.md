---
name: c-debugging
description: Use when diagnosing a C fault interactively. Covers GDB workflow, core dump capture and analysis, backtraces with optimized builds, watchpoints and data breakpoints, printf and log instrumentation, bisection and minimal reproducers, gdb debugging aids and pretty printers. Not for performance analysis (see c-performance-tracing), sanitizer build setup (see c-sanitizers-and-runtime-checks), JTAG targets (see c-embedded-debugging).
---

# Debugging

## Scope
In: interactive diagnosis of a crash, wrong result, or heisenbug — GDB workflow, core
analysis, watchpoints, instrumentation, and reduction to a minimal reproducer.
Out (see other skills): where time goes → c-performance-tracing, sanitizer build flags and
report reading → c-sanitizers-and-runtime-checks, JTAG/SWD targets → c-embedded-debugging,
kernel oops and ftrace → c-kernel-debugging-tracing, log design → c-logging-and-diagnostics.

## Workflow
1. **Get a reproducer first.** A deterministic one-command reproduction is worth more than
   any amount of stepping. If it is intermittent, make it more likely (loop it, add load,
   fix the seed) before touching a debugger.
2. **Capture the failure in a core dump** rather than attaching live when the fault is a
   crash: `ulimit -c unlimited`, check `/proc/sys/kernel/core_pattern`, then analyse the
   binary plus its debug symbols offline.
3. **Read the crash before changing code**: `bt full`, the faulting instruction
   (`x/i $pc`), the register values, and the source line. Decide what the pointer or index
   actually held.
4. **Instrument cheaply when the debugger cannot see it**: a targeted `printf` with
   `fflush(stdout)`, a counter, or a watchpoint on the variable that goes wrong. Logging a
   loop 10 million times is not instrumentation, it is a new program.
5. **Bisect** the change set (`git bisect`) or the input (delete half the file, halve the
   config) until the smallest failing case remains.
6. **Fix the cause, then write the regression test** (see c-unit-testing) that would have
   caught it, and confirm the bug cannot return.

## Core dumps
```bash
ulimit -c unlimited
cat /proc/sys/kernel/core_pattern          # systemd-coredump? a plain ./core file?
gdb ./prog /path/to/core
(gdb) bt 20                # the stack at the fault
(gdb) frame 3              # pick the frame that owns the bad value
(gdb) info args; info locals
(gdb) p *ptr@8             # eight objects past ptr — is this a buffer overrun?
(gdb) x/32gx $rdi          # raw bytes: ASCII? a pointer? 0xdeadbeef poison?
(gdb) info registers; x/i $pc
```
- A core without symbols means a missing debug build or a stripped binary: install the
  matching `dbgsym`/`-debuginfo`, or rebuild with `-g` and the same flags.
- `systemd-coredump`: `coredumpctl list`, `coredumpctl gdb <pid>` unpacks the right core.
- Optimized builds: values are frequently `<optimized out>`. Rebuild that file with
  `-O0 -g` (or `-Og`) rather than guessing; `disassemble /s` shows what the compiler kept.
- A backtrace full of `??` usually means a stack overwrite or a missing frame pointer —
  rebuild with `-fno-omit-frame-pointer`, or use `bt` with the `.eh_frame` unwind (default).

## Finding who corrupted a value
- **Watchpoint**: `watch var`, `watch *(int *)0x7ffd...`, `watch -l ptr->count` — the
  debugger stops on the write, not on the later crash. This is the fastest way to find a
  stray write, and it is slow, so gate it with a condition:
  `watch *(uint32_t *)p if p->magic == 0x1234`.
- **Catch the syscall or signal**: `catch syscall open`, `handle SIGPIPE stop nopass`,
  `catch signal SIGSEGV` to stop before the default handler runs.
- **Non-stop / multi-thread**: `info threads`, `thread apply all bt` — a crash in one thread
  is often caused by another; look for a thread inside `free` while a peer reads.
- **Sanitizers beat watchpoints** for heap overflow and use-after-free; switch to
  c-sanitizers-and-runtime-checks rather than watching heap addresses by hand.

## Instrumentation that survives optimization
```c
#define TRACE(fmt, ...) do { if (dbg_) fprintf(stderr, "[%s:%d] " fmt "\n", \
        __func__, __LINE__, ##__VA_ARGS__); fflush(stderr); } while (0)
```
- One flag (`dbg_` from an environment variable) gates it, so the instrumented build is the
  shipped build.
- `fflush` immediately: a crash after an unflushed write loses the last lines.
- Print addresses and lengths, not just names: `TRACE("buf=%p len=%zu cap=%zu", (void *)b, n, cap)`.
- For a bug that only appears at scale, log a hash of the state per iteration and diff two
  runs — that finds the first divergent iteration without reading a million lines.

## Reduction rules
- Delete inputs by halves until the smallest failing input remains; keep it as a test file.
- Delete code by stubbing calls that are not on the suspect path; a 40-line reproducer is a
  fix, a 4000-line one is a mystery.
- Remove concurrency: if a single-threaded run reproduces, the race is not the cause.
- Remove the environment: run under a minimal container or with default config to rule out
  deployment differences.

## Rules
- Never "fix" a crash by adding a null check before you know why the pointer was null.
- Never debug a stripped, optimized build when you can rebuild it; guessing costs more.
- Never leave the debug instrumentation on by default; the flag must default to off.
- Never ship a fix without a regression test that fails without it (see c-unit-testing).
- Never trust a heisenbug's first theory: confirm with a watchpoint or a sanitizer, not with
  a sleep.
- Never run the debugger as a different user than the process expects; paths, permissions,
  and environment differences create phantom bugs.

## Done when
- A minimal reproducer exists as a file or command line, and it fails deterministically.
- The root cause is stated in one sentence, with the evidence (watchpoint hit, sanitizer
  report, or the offending line in the disassembly).
- A regression test fails before the fix and passes after it.
- Temporary instrumentation, debug flags, and `printf` lines are removed or gated off.
