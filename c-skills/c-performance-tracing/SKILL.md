---
name: c-performance-tracing
description: Use when analyzing a running Linux process. Covers perf record and report, strace and ltrace, off-CPU and syscall cost, flamegraphs, eBPF tooling such as biopipe and offcputime, scheduling latency views. Not for writing BPF programs (see c-ebpf-programs), source-level profiling workflow (see c-performance-optimization), kernel-side tracing internals (see c-kernel-debugging-tracing).
---

# Performance Tracing a Running Linux Process

The process is already running and you must explain what it is doing. Attach to a live
PID, answer one question with the cheapest tool that answers it, then detach. Sampling
reports on-CPU work only; waiting time needs scheduler events or a kprobe.

## Scope
In: live behaviour of a Linux process — on-CPU hot spots, off-CPU waits, syscall volume
and latency, cache and false-sharing effects, run-queue delay, block I/O, folded stacks
for flamegraphs.
Out (see other skills): authoring BPF programs → c-ebpf-programs, changing source to make
it faster → c-performance-optimization, ftrace and kernel tracer internals →
c-kernel-debugging-tracing, interactive fault and core-dump analysis → c-debugging, hard
latency guarantees → c-linux-realtime, build flags that make a binary analyzable →
c-compiler-linker-usage, repeatable timing harnesses → c-benchmarking.

## Workflow
1. **Name the question before attaching.** "What burns CPU" is sampled; "why is it slow"
   is usually off-CPU, and a CPU profile of it shows nothing useful.
2. **Prove the target is analyzable** (see Making the target analyzable). A capture full
   of `[unknown]` frames or `[Missing]` build-ids is not evidence.
3. **Take the on-CPU profile first**: `perf record -F 99 -g -p PID -- sleep 30`, then
   `perf report --sort=dso,symbol` and `perf annotate` on the top symbol.
4. **If CPU is low but latency is bad, switch to off-CPU**: `perf sched timehist` or
   `offcputime-bpfcc -pf 30`. Never call the process idle from a thin CPU profile.
5. **Quantify syscalls only after perf points there**: prefer `perf trace -p PID -T`;
   reach for `strace` only on a canary or for a few seconds (see Rules).
6. **Correlate with the system**: `pidstat -t -p PID 1`, `mpstat -P ALL 1`, `iostat -x 1`
   to rule out steal, a noisy neighbour, or a saturated device before blaming code.
7. **Verify**: on-CPU sample time plus off-CPU time should roughly equal the window's
   wall time; attach PID, tool, and window to every claim.

## Question to tool
| Question | Command | How to read it |
|---|---|---|
| Which functions burn CPU | `perf record -F 99 -g -p PID -- sleep 30; perf report` | Overhead % per symbol; `-g folded` expands call chains |
| Which source lines | `perf annotate --symbol=NAME --line-numbers` | Samples cluster on one load, store, or branch |
| Where it waits (off-CPU) | `perf record -e sched:sched_switch -e sched:sched_wakeup -g -p PID -- sleep 30; perf sched timehist` | `wait time` = run-queue delay, `sleep time` = blocked; long sleep with no I/O = lock or condvar |
| Off-CPU as flamegraph | `offcputime-bpfcc -pf 30 > off.folded; flamegraph.pl < off.folded > off.svg` | Width is blocked time, not CPU time |
| Syscall volume | `strace -c -f -p PID` (Ctrl-C) or `perf trace -p PID --summary` | Count and errors per call; a huge `futex` count means contention, a `read`/`write` storm means buffering is off |
| Syscall latency | `strace -T -tt -e trace=network -p PID` | Duration in `<...>` after each call; use `perf trace -p PID -T` in production |
| Library calls | `ltrace -c -p PID`, add `-S` to include syscalls | Calls per library function; needs dynamic, unstripped libraries |
| Cache and IPC | `perf stat -p PID -e cycles,instructions,cache-references,cache-misses,branch-misses` | IPC = instructions/cycles; under 1.0 with a high miss ratio means memory bound |
| False sharing | `perf c2c record -a -- sleep 30; perf c2c report` | Shared Data Cache Line Table: high HITM % on one line = one cache line shared across cores |
| Run-queue delay | `perf sched latency`, `pidstat -t -p PID 1` | Average and max delay in ms; `%wait` and `cswch/s` per thread |
| Block I/O | `biolatency` (histogram), `biosnoop -p PID` (per I/O) | Latency is device completion time; a fat tail is the device or queue, not your code |
| One function's latency | `funclatency -p PID '/usr/lib/libc.so.6:malloc'` | Histogram per call; `-p` filters to one process |
| Live view, no capture file | `perf top -p PID --call-graph=dwarf` | Same symbols as `perf report`, no disk cost |

## Making the target analyzable
- Build with `-g` and `-fno-omit-frame-pointer` (see c-compiler-linker-usage); without
  them `-g` unwinding silently truncates stacks to one or two frames.
- No frame pointers: record with `perf record --call-graph=dwarf -F 99`. Deeper stacks,
  much larger `perf.data`, higher overhead — drop to `-F 49` if the host is busy.
- Symbols must match the running binary: `perf buildid-list -i perf.data` shows
  `[Missing]`; fix with `perf buildid-cache --add ./prog` or ship symbols via
  `perf archive`.
- Prerequisites: `/proc/sys/kernel/perf_event_paranoid` must be ≤ 2 for your own process
  and ≤ 1 for system-wide or kernel events; `kernel.kptr_restrict=0` for kernel symbols.
  Prefer `sudo` for one capture over weakening both permanently.
- `perf list` shows which events this kernel and PMU actually support; `perf check`
  reports the current paranoid setting.

## Sampling and flamegraphs
- Use `-F 99`, not `-F 100` or `-F 1000`: a round rate can lockstep with timers and
  bias every sample onto one code path. Use `-c PERIOD` only for event counts.
- Always bound scope (`-p PID`) and duration (`-- sleep 30`); use `-a` only when you
  genuinely need whole-system context.
- Flamegraph pipeline: `perf script -i perf.data | stackcollapse-perf.pl | flamegraph.pl > on.svg`.
  Folded stacks are only as good as the unwinder, so frame pointers or dwarf unwind must
  be decided at record time — you cannot recover them afterwards.
- Re-orient an existing capture instead of re-recording:
  `perf report -i perf.data -g 'graph,0.5,callee'`.

## Production safety
- `strace -f` and `ltrace -f` stop every thread on every syscall through ptrace; on a
  busy service that multiplies latency by an order of magnitude and trips health checks.
  Prefer `perf trace`, or a BPF tool that aggregates in kernel and ships only counts.
- `perf record -F 99 -g` costs roughly 1-3 % of one core; `--call-graph=dwarf` costs far
  more because each sample copies the stack. Lower `-F` before you stop measuring.
- Write to scratch space (`-o /tmp/perf.data -m 4096`); a 30 s system-wide dwarf capture
  can be gigabytes and filling the root filesystem takes down the host you are debugging.
- Never attach to PID 1, a container init, or a process holding the lock you are
  investigating without a maintenance window.

## Rules
- Never report a profile containing `[unknown]` frames or `[Missing]` build-ids; fix
  symbols and re-record.
- Never use `strace -f` or `ltrace -f` on a production service to measure volume.
- Never conclude "the process is idle" from a thin on-CPU profile; measure off-CPU time.
- Never profile a `-O0` or `-g0` build and present it as the production profile.
- Never leave `perf_event_paranoid` or `kptr_restrict` weakened after the session.
- Never write a BPF program from this skill (see c-ebpf-programs) and never change source
  to fix a hot spot here (see c-performance-optimization).
- Always state PID, tool, and sampling window with any claim about where time goes.

## Done when
- Every claim names the tool, the exact command, and the sampling window.
- On-CPU sample time plus off-CPU time accounts for the window's wall time.
- A flamegraph or `perf report` top-5 exists with matching build-ids and no `[unknown]`.
- `pgrep -a -f 'strace|ltrace|perf record'` returns nothing, and
  `cat /proc/sys/kernel/perf_event_paranoid` shows its original value.
