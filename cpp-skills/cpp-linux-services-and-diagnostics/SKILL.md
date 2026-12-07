---
name: cpp-linux-services-and-diagnostics
description: Use when integrating C++ applications with Linux service infrastructure and operations. Covers systemd unit integration, sd-bus and D-Bus usage, journald logging, crash reporting and core-dump wiring, health and readiness surfaces, operational diagnostics. Not for log message design (out of scope for this area), process and signal mechanics (see cpp-processes-signals-and-ipc), benchmarking methodology (see cpp-benchmarking).
---

# Linux Services and Diagnostics

## Scope
In: systemd unit contracts for C++ daemons, readiness and watchdog signaling, D-Bus interfaces via sd-bus, journald-native logging, core-dump and crash-capture wiring, health and readiness surfaces, operator-facing diagnostics.
Out (see other skills): log message content and structure → out of scope for this area; fork, exec, and signal mechanics → cpp-processes-signals-and-ipc; core-dump post-mortem analysis → cpp-debugging-and-profiling; performance measurement → cpp-benchmarking; HTTP or socket transport implementation → cpp-networking-and-async-io; packaging and rollout → cpp-release-and-deployment; image integration on embedded targets → cpp-embedded-linux-integration; descriptor RAII wrappers → cpp-posix-resource-wrappers.

## Workflow
1. **Classify the process** as long-running daemon, socket-activated responder, or one-shot job; that choice fixes the unit type in the table below. Never wrap `ExecStart` in a shell — the shell becomes the main process and breaks cgroup accounting and signals.
2. **Write the unit** with absolute `ExecStart`, `Restart=` only where restart is safe (idempotent work), and resource guards (`MemoryMax=`, `LimitNOFILE=`) sized from measured use, not guesses. Run `systemd-analyze verify <unit>` before enabling.
3. **Signal readiness** with `sd_notify(0, "READY=1\n")` only after the service can accept its first request — listen sockets bound, dependencies probed. Declare `Type=notify` only if the binary really calls sd_notify; otherwise systemd waits out the timeout and the state is a lie.
4. **Add a watchdog** (`WatchdogSec=` plus periodic `WATCHDOG=1`) only for loops that can wedge without exiting; a watchdog on a process that already dies on failure just delays the restart.
5. **Choose the D-Bus stack** from the table below: default to sd-bus; take the bus name before READY=1 so clients never race startup.
6. **Log to the journal** with structured fields (`sd_journal_send`), keep a stderr fallback for foreground runs, and never open private log files under `/var/log` when journald owns the machine.
7. **Wire crash capture**: keep unstripped binaries or matching debuginfo, confirm `/proc/sys/kernel/core_pattern` pipes to systemd-coredump, set `LimitCORE=infinity` in the unit. An in-process handler may do only async-signal-safe work → cpp-processes-signals-and-ipc.
8. **Expose health** per the surface table: define "healthy" as observable facts (loop progressing, dependencies reachable), never as uptime.
9. **Verify**: `systemd-analyze verify` exits 0, `systemctl show -p Result,ExecMainStatus` reports success, the journal shows READY=1, and a deliberate `kill -SEGV` on a test instance produces a `coredumpctl` entry with a matching build-id.

## Unit types and lifecycle
| Situation | Unit setting | Rule |
|---|---|---|
| Daemon that can say when it is ready | `Type=notify` | pair with sd_notify READY=1; default choice for new services |
| Daemon with no readiness signal | `Type=simple` | systemd considers it up at fork; fine for tools, weak for services with clients |
| Socket-activated responder | `Accept=no` + `Type=notify` | systemd passes fds via `LISTEN_FDS` (`sd_listen_fds`); bind before READY=1 |
| One-shot job (migration, sync) | `Type=oneshot` | `RemainAfterExit=yes` only when the effect persists after exit |
| Forking daemon | `Type=forking` + `PIDFile=` | legacy; refactor toward notify instead of trusting pid files |

```c
#include <systemd/sd-daemon.h>
sd_notify(0, "READY=1\n");        /* after the first request can be served */
if (watchdog_usec)                /* every WatchdogSec/2, in the main loop */
    sd_notify(0, "WATCHDOG=1\n");
```

## D-Bus and journald
| Need | Choose | Why |
|---|---|---|
| A few interfaces on the system or session bus | sd-bus (libsystemd) | no codegen step, same library as sd_notify, small binary |
| Large published interface set (NetworkManager-class) | codegen stack such as sdbus-c++ | introspection-XML generation pays off at scale |
| Hand-rolled D-Bus wire encoding | never | message-serial and authentication bugs are not worth owning |

```c
sd_bus *bus = nullptr;
sd_bus_open_system(&bus);
sd_bus_request_name(bus, "com.example.daemon", 0);   /* before READY=1 */
sd_journal_send("MESSAGE=job finished", "PRIORITY=6",
                "JOB_ID=%s", job_id.c_str(), nullptr);
/* operator query: journalctl JOB_ID=42 -u myservice.service */
```

## Crash capture and health surfaces
```sh
cat /proc/sys/kernel/core_pattern   # must pipe to systemd-coredump
coredumpctl list com.example.daemon # recent crashes for the unit
coredumpctl info <id>               # symbolized stack, build-id, unit
coredumpctl dump <id> -o core       # extract for gdb -> cpp-debugging-and-profiling
```
In-process capture is acceptable only where external capture is impossible (no systemd-coredump, container without a coredump pipe): the handler records the faulting address with async-signal-safe calls, then `_exit(128 + sig)`. A core without matching symbols or debuginfo is not a deliverable.

| Surface | Mechanism | Operator check |
|---|---|---|
| Readiness | `Type=notify` + READY=1 | `systemctl show -p SubState` is `running` only when truly ready |
| Liveness | `WatchdogSec=` + WATCHDOG=1 | wedged loop is killed and restarted; journald records the reason |
| Health probe | D-Bus property or local socket | reports loop progress and dependency reachability, not just 200 |

## Rules
- Never declare `Type=notify` without a real sd_notify call, and never send READY=1 before the service can accept work.
- Never wrap `ExecStart` in a shell or daemonize with `&`; systemd must own the main PID.
- Prefer sd-bus over hand-rolled D-Bus wire code; take the bus name before signaling readiness.
- Never write private log files when journald is present; emit structured fields so operators filter with `journalctl KEY=value`.
- Never ship stripped binaries without matching debuginfo; every coredumpctl backtrace must symbolize.
- Never do non-async-signal-safe work in a crash handler; prefer external capture via systemd-coredump.
- Never report uptime as health; the probe must reflect loop progress and dependency state.
- Prefer `Restart=on-failure` bounded by `StartLimitIntervalSec=`/`StartLimitBurst=` over unconditional restart.

## Done when
- `systemd-analyze verify <unit>` exits 0 and the unit uses absolute paths, explicit resource limits, and a restart policy with a written rationale.
- After start, `systemctl show -p Result,ExecMainStatus` shows `Result=success` and the journal shows READY=1; SIGTERM stops the unit without a timeout kill.
- `journalctl -u <unit> <FIELD>=value` filters at least one structured field the service emits.
- A deliberate `kill -SEGV` on a test instance appears in `coredumpctl list` with a symbolizable stack or matching build-id.
- Readiness, liveness, and health are three distinct observable checks, each exercised by at least one integration test → cpp-integration-testing.
