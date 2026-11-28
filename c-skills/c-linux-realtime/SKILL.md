---
name: c-linux-realtime
description: Use when a Linux userspace workload needs bounded latency. Covers SCHED_FIFO and SCHED_DEADLINE, PREEMPT_RT assumptions, clock_gettime and CLOCK_MONOTONIC versus REALTIME, priority inversion, memory locking, jitter measurement and acceptance thresholds. Not for general profiling (see c-performance-optimization), RTOS scheduling (see c-rtos-development), CPU affinity basics (see c-threads-in-linux).
---

# Linux Userspace Real-Time

Real-time means **bounded** latency, not fast latency — throughput work does not belong here. Hard RT misses cause a failure (motion control, protection relay), firm RT discards a late result as useless (a video frame), soft RT merely degrades (audio, telemetry). In all three the deliverable is a latency budget whose worst case is *measured*: report p99/p999/max and the histogram, never the mean.

## Scope
In: latency budgets and their acceptance evidence, SCHED_FIFO and SCHED_DEADLINE usage, PREEMPT_RT and boot configuration, CPU frequency and idle states, memory locking, priority inversion, jitter measurement, drift-free periodic loops.
Out (see other skills): throughput work → c-performance-optimization, scheduling and lock primitives without a latency budget → c-concurrency-and-atomics and c-threads-in-linux, kernel-side RT and interrupt handling → c-kernel-subsystem-frameworks and c-kernel-interrupts-and-deferred-work, tracing the tail → c-performance-tracing, outlier statistics → c-benchmarking.

## Workflow
1. **Write the budget first**: period, deadline, tolerated p999 and max, plus the workload that must run while it is measured. No budget → ask; tuning without one is noise.
2. **Measure before tuning**: `cyclictest -p 99 -m -i 1000 -h 1000 -a 3 -l 100000 -q` is the reference benchmark (`-a` pins it to CPU 3); every other tool only attributes the tail it shows.
3. **Attribute the tail**: `hwlatdetect` for firmware/SMI holes, then the ftrace tracers `irqsoff`, `preemptoff`, `wakeup_rt` to name the offending path.
4. **Fix the platform**: PREEMPT_RT kernel, housekeeping split on the boot cmdline, performance governor, deep idle states off (see Kernel and boot configuration).
5. **Fix the process**: RT policy and privilege, `mlockall` plus prefaulting, pinned affinity, priority-inheriting locks, allocation-free hot path.
6. **Shrink the RT work**: measure worst-case execution time and keep headroom; move non-RT work to `SCHED_OTHER` behind a lock-free ring or `eventfd`.
7. **Verify**: re-run cyclictest on the production CPU set with the real workload under production load; compare max against the budget, not against the last run.
8. **Gate it**: a CI or nightly job fails when measured p999 exceeds the budget (see c-ci-cd).

## Measurement tools
| Tool | Command | What it proves |
|---|---|---|
| `cyclictest` | `cyclictest -p 99 -m -i 1000 -h 1000 -a 3 -l 100000` | timer wakeup plus execution latency; `-m` mlocks, `-h 1000` histograms to 1 ms, `-a 3` pins to CPU 3 |
| `pi_stress` | `pi_stress -g 2000 -t 4 -T 10` | priority-inversion chains; any reported inversion is a kernel or lock defect |
| `signaltest` | `signaltest -p 99 -m -i 1000 -l 100000` | latency of threads woken by a signal |
| `oslat` | `oslat -c 0-1 -C 2-3 -T 10s` | OS-induced latency with the timer removed: it busy-polls, so every spike is the kernel |
| `hwlatdetect` | `hwlatdetect --Threshold=50 --duration=10m` | firmware/SMI holes; the hwlat tracer runs above the kernel |
| ftrace | `echo irqsoff > /sys/kernel/debug/tracing/current_tracer; cat trace` | the function that disabled interrupts or preempted an RT task |

Record p99/p999/max with run length and load state; histogram and outlier discipline lives in c-benchmarking.

## Kernel and boot configuration
```bash
uname -a                                # the string must contain PREEMPT_RT (or PREEMPT_DYNAMIC)
cat /sys/kernel/realtime                # 1 on RT builds, where the file exists
cat /sys/kernel/debug/sched/preempt     # 6.12+: none / dynamic / full
cpupower frequency-set -g performance; cpupower idle-set -D 0   # no frequency ramp, no deep idle
```

| Boot option | Effect | Caveat |
|---|---|---|
| `isolcpus=managed_irq,domain,3` | keeps the scheduler and device IRQs off CPU 3 | housekeeping CPUs must absorb that work |
| `nohz_full=3 rcu_nocbs=3` | no periodic tick, RCU callbacks run elsewhere | must be a subset of the isolated set |
| `nowatchdog tsc=reliable` | drops soft-lockup watchdog writes and TSC revalidation | keep watchdogs on during bring-up |
| `intel_idle.max_cstate=0 processor.max_cstate=1` | no deep idle states | idle-state exit latency is what shows up as a 100 µs spike |
| `idle=poll` | zero idle-exit latency | cores run hot and can thermally throttle, which makes the tail worse |

SMI latency is the one source you cannot fix in userspace: `hwlatdetect` proves it, and the fix is BIOS or board choice, not code.

## Process-side setup
```c
#include <sched.h>
#include <sys/mman.h>
#include <sys/resource.h>
struct sched_param sp = { .sched_priority = 90 };
sched_setscheduler(0, SCHED_FIFO, &sp);  /* or pthread_attr_setschedpolicy */
setrlimit(RLIMIT_MEMLOCK, &(struct rlimit){ RLIM_INFINITY, RLIM_INFINITY });
mlockall(MCL_CURRENT | MCL_FUTURE);      /* ENOMEM here is the limit, not RAM */
```
- Privilege: `ulimit -r 99`, or `/etc/security/limits.conf` line `@rt - rtprio 99`, or `CAP_SYS_NICE` on the service; launch with `chrt -f 90 ./prog` and confirm with `chrt -p PID`.
- Prefault at init: `mmap(..., MAP_POPULATE)`, touch every page of every buffer, pre-touch the thread stack and give it a known size via `pthread_attr_setstacksize`. One page fault in the hot path is an unbounded stall.
- No `malloc`/`free` in the hot path: pre-allocate or pool it (see c-data-structures) and keep the RT working set small enough to stay cache-resident.
- No `printf`, locale switching, or `dlopen` in the hot path; log into a pre-allocated ring and drain it elsewhere (see c-logging-and-diagnostics).
- Floating point is forbidden only in kernel thread context; userspace FP is fine.

## Latency sources and their fixes
| Source | Symptom | Fix |
|---|---|---|
| priority inversion | `wakeup_rt` latency while a lower-priority task holds a lock | `pthread_mutexattr_setprotocol(&a, PTHREAD_PRIO_INHERIT)` — mandatory for every lock an RT thread takes |
| CPU migration | bimodal histogram, one core clean | `pthread_setaffinity_np` or `taskset -c 3` |
| device IRQs | spikes aligned with traffic on one device | `echo 7 > /proc/irq/N/smp_affinity` moves IRQs off isolated CPUs; `systemctl stop irqbalance` or give it a CPU mask |
| kernel preemption, RCU | long `irqsoff` traces | PREEMPT_RT plus `rcu_nocbs=` |
| RT throttling | the whole box stalls | keep `kernel.sched_rt_runtime_us` at its default 950000, bound your own thread, add a watchdog |
| `mlockall` failure | ENOMEM and `VmLck` stays 0 | raise `RLIMIT_MEMLOCK` or grant `CAP_IPC_LOCK`, then re-check |
| idle-state exit | ~100 µs spikes after quiet periods | `cpupower idle-set -D 0`, or `idle=poll` if thermals allow |
## Design rules for the RT path
- Keep the RT work small and periodic: measure WCET and leave headroom. A 1 ms period with 900 µs of WCET is a bug, not a tuning problem.
- Do non-RT work on `SCHED_OTHER` and hand off through a lock-free ring or `eventfd` (see c-concurrency-and-atomics); never let a bursty stage share the RT thread.
- Prefer `SCHED_DEADLINE` when you can state the budget: it admits and throttles instead of starving the box the way bare `SCHED_FIFO` can.
- Drive the period from `clock_gettime(CLOCK_MONOTONIC, ...)`, never `CLOCK_REALTIME` (NTP steps it), and use absolute sleeps so drift cannot accumulate.
```c
struct sched_attr a = { .size = sizeof a, .sched_policy = SCHED_DEADLINE,
    .sched_runtime = 200000, .sched_deadline = 1000000, .sched_period = 1000000 };
sched_setattr(0, &a, 0);
clock_gettime(CLOCK_MONOTONIC, &next);
for (;;) { work();                                /* bounded, no allocation */
    next.tv_nsec += PERIOD_NS;
    if (next.tv_nsec >= 1000000000L) { next.tv_sec++; next.tv_nsec -= 1000000000L; }
    clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &next, NULL); }
```

## Rules
- Never report a mean latency; report p99, p999 and max with run length and load state.
- Never tune before measuring, and never measure on an idle box and claim the result.
- Never take a plain mutex on the RT path; `PTHREAD_PRIO_INHERIT` is mandatory for any lock an RT thread can touch.
- Never allocate, fault, `printf`, switch locale, or `dlopen` inside the hot path.
- Never set `kernel.sched_rt_runtime_us = -1`: one runaway RT thread starves the host.
- Never claim real-time support without naming the kernel — PREEMPT_RT, or the accepted `PREEMPT_DYNAMIC`/threaded fallback and what it costs you.
- SMI and firmware holes are not fixable in userspace; report them, do not code around them.

## Done when
- A written budget exists: period, deadline, tolerated p999 and max.
- cyclictest on the production CPU set with the workload under load shows max within budget, histogram attached.
- `uname -a` shows the RT kernel, deep idle states are off, the governor is performance, device IRQs are off the RT CPU, and `irqbalance` is stopped or masked to that CPU set.
- `mlockall` returns 0 and `grep VmLck /proc/PID/status` covers the resident set.
- Every RT-path lock uses `PTHREAD_PRIO_INHERIT`, affinity is pinned, and `chrt -p PID` shows SCHED_FIFO or SCHED_DEADLINE.
- A gate exists that fails the build when measured p999 exceeds the budget.
