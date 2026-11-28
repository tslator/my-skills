---
name: c-kernel-debugging-tracing
description: Use when diagnosing Linux kernel code. Covers printk levels and dynamic debug, dmesg and oops decoding, ftrace and function graph, lockdep and KCSAN, KASAN, KGDB and kdump, sysrq and hung-task analysis, module-specific tracepoints. Not for userspace perf workflows (see c-performance-tracing), BPF program authoring (see c-ebpf-programs), userspace GDB (see c-debugging).
---

# Kernel Debugging and Tracing

## Scope
In: printk discipline and dynamic debug, oops/panic decoding, ftrace and function-graph,
lockdep/KCSAN/KASAN/kmemleak evidence, KGDB and kdump, sysrq, hung-task analysis,
module tracepoints.
Out (see other skills): userspace perf workflows → c-performance-tracing, writing BPF
programs → c-ebpf-programs, userspace GDB → c-debugging, latency budgets →
c-linux-realtime, lock design → c-kernel-synchronization.

## Workflow
1. **Reproduce with debug configs on**: `KASAN`, `PROVE_LOCKING`, `DEBUG_ATOMIC_SLEEP`,
   `DEBUG_OBJECTS`, `LOCKUP_DETECTOR` turn silent corruption into named faults →
   c-kernel-testing for the rig. A bug "fixed" without one of these catching it first is
   usually still present.
2. **Read faults bottom-up**: the `BUG:`/`Oops:` header line gives the type (NULL, paging
   request at address X, BUG_ON); the call trace names the path; decode addresses with
   `addr2line -e vmlinux <addr>` or feed the whole oops to `scripts/decode_stacktrace.sh`.
   Address `0x10`-ish = NULL + struct offset → the field tells you which pointer was NULL.
3. **Escalate observation tools in order**: `dmesg` + dynamic debug → `ftrace` function
   graph for call sequences → `perf`/BPF only when the fault is timing-dependent →
   c-performance-tracing, c-ebpf-programs.
4. **For hangs**: `sysrq` (`echo w > /proc/sysrq-trigger` dumps blocked tasks; `t` dumps
   stacks) then read `hung_task` messages for the blocked stack; lockdep reports name the
   lock chain.
5. **For post-mortems on production**: enable kdump (`crash` on the vmcore), record
   `pmsg`/`dmesg` buffers; `crash> bt`, `log`, `struct` commands replace guessing.
6. **Verify**: the original reproducer now hits a clean path, and the debug config that
   caught it stays enabled in CI so it cannot regress → c-ci-cd.

## Logging discipline
- `pr_info`/`pr_err`/`pr_debug` with a `KBUILD_MODNAME` prefix; never `printk` without a
  level — levelless messages inherit console_loglevel spam.
- `pr_debug`/`dev_dbg` compile out; enable per-file at runtime:
  `echo 'module foo +p' > /sys/kernel/debug/dynamic_debug/control` (also `file foo.c line
  120 +p`); `=p` shows call sites, `+t` traces function entry/exit.
- Rate-limit noisy paths (`pr_*_ratelimited`) — a 10k-line-per-second oops of logs hides
  the one message that mattered.

## ftrace essentials (`/sys/kernel/debug/tracing`)
```sh
echo function_graph > current_tracer          # call tree with durations
echo foo_* > set_ftrace_filter                # your driver's functions only
echo 1 > options/func_stack_trace
cat trace_pipe                                # live
# event example: irq events
echo 1 > events/irq/irq_handler_entry/enable
```
- `function` for "was it called", `function_graph` for "in what order, how long";
  func_stack_trace ties a spike to a path → c-performance-tracing for CPU attribution.
- `trace_printk()` in code writes to the ring buffer without touching the console — the
  right tool for IRQ-context tracing; strip before submission.
- Add a module tracepoint (`TRACE_EVENT` in `<trace/events/foo.h>`) when a value must be
  sampled continuously; consumers then never need dynamic debug.

## The sanitizer/debug evidence table
| Tool | Catches | Signature in log |
|---|---|---|
| KASAN | UAF, slab/page/stack OOB | `BUG: KASAN: use-after-free in ...` |
| KCSAN | data races (unsynchronized) | `BUG: KCSAN: data-race in ...` |
| lockdep | lock order, sleep-in-atomic, bad irq state | `possible circular locking dependency` |
| kmemleak | unreferenced allocations | `unreferenced object ... comm "insmod"` |
| DEBUG_OBJECTS | freed timer/work/rb reused | `ODEBUG: free active (active state 0)` |
| hung/softlockup detectors | stuck tasks, CPU spin | `task X blocked for more than 120 seconds` |

- KCSAN needs `CONFIG_KCSAN` and a dedicated run (it is not free); lockdep warnings must
  be read fully — the "other instance that took it in the other order" half is the clue.
- kmemleak reports need `echo scan > /sys/kernel/debug/kmemleak` first; leaks that appear
  only after bind/unbind loops are driver lifetime bugs → c-kernel-memory-and-dma.

## Crash analysis
- Oops anatomy: `CPU: N PID: ... Comm: ...`, `RIP: func+0x/0x` (decode with
  `addr2line -e vmlinux`), `Call Trace`, `Code:` bytes; taint flags (`G`, `O`, `P`) tell
  you whether out-of-tree modules are implicated → c-kernel-module-basics.
- kdump: `crash vmlinux /var/crash/*/vmcore` → `bt`, `log`, `ps`, `files <task>`; capture
  `dmesg` before panic via `pstore`/`ramoops` on embedded targets.
- KGDB (`console=ttyS0,115200 kgdboc=ttyS0,115200 kgdbwait`) for live stepping in QEMU —
  last resort; breakpoints change timing and hide races.
- Sysrq via `/proc/sysrq-trigger` when the shell is gone: `l` (all CPU stacks), `w`
  (blocked tasks), `m` (meminfo), `b` (reboot) — wire a magic-SysRQ key or UART on
  embedded boards → c-embedded-debugging.

## Rules
- Never ship a fix whose root cause was guessed without a sanitizer/ftrace trace naming it.
- Never leave `trace_printk` or `pr_info` debug spam in submitted code →
  c-kernel-contribution-workflow.
- Never debug a race with KGDB breakpoints alone; confirm with KCSAN or lockdep evidence.
- Never disable lockdep/KASAN to "make the build faster" on a bug-hunting branch.
- Always decode every address in an oops before theorizing (stacks lie when truncated).
- Always keep the debug-config boot that reproduced the bug as the regression test.

## Done when
- The bug's fault signature (KASAN/lockdep/KCSAN/oops line) is captured and then absent
  after the fix, on the same reproducer.
- The debug configs that caught it are enabled in the test rig permanently.
- The oops decode (function + line) matches the fix location — no "fixed something else".
- No debug logging, `trace_printk`, or ftrace filters remain in the submitted diff.
- CI runs the reproducer under the debug configs and passes → c-kernel-testing.
