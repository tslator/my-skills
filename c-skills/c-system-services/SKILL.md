---
name: c-system-services
description: Use when shipping a long-running Linux service written in C. Covers systemd unit files and types, sd_notify and watchdog hooks, socket activation, journald logging, privilege separation and capabilities, drop-in configuration, reload and graceful shutdown. Not for daemonizing without systemd (see c-processes-and-signals), release packaging (see c-release-and-versioning), log design (see c-logging-and-diagnostics).
---

# System Services

## Scope
In: systemd unit design, unit types, `sd_notify` and watchdog, socket activation, journald
integration, privilege separation and capabilities, drop-ins, reload and shutdown wiring.
Out (see other skills): classic daemonizing for non-systemd hosts → c-processes-and-signals,
what to log and log levels → c-logging-and-diagnostics, packaging the artifact →
c-release-and-versioning, signal handler internals → c-processes-and-signals.

## Workflow
1. **Pick the unit type by what the process does at startup**: `Type=exec` when systemd
   needs no readiness signal (the default; never `Type=simple` folklore — `exec` proves the
   binary exists), `Type=notify` when the app has a real ready point, `Type=oneshot` for
   run-to-completion jobs.
2. **Prefer socket activation over self-binding**: `Type=notify` + a `.socket` unit lets
   systemd own the listening fd, starts on demand, and removes the bind race on boot.
3. **Drop privileges in the unit, not in code**: `User=`/`Group=`, then the hardening set
   (`NoNewPrivileges`, `ProtectSystem=strict`, `ReadWritePaths`, `CapabilityBoundingSet`).
   Code that setuid's itself is audited forever; unit directives are declarative.
4. **Wire the lifecycle**: handle `SIGTERM` as "begin shutdown, stop accepting, drain,
   exit"; set `TimeoutStopSec` above your drain time; use `ExecReload` + `SIGHUP` for
   config reload.
5. **Verify**: `systemd-analyze verify myservice.service`, then test start, crash-restart,
   reload, and stop-under-load; check `journalctl -u myservice` shows the ready signal and
   clean exit code.

## Unit skeleton
```ini
[Unit]
Description=My service
After=network-online.target
Wants=network-online.target

[Service]
Type=notify
ExecStart=/usr/lib/myapp/myapp
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=2s
WatchdogSec=30
User=myapp
DynamicUser=yes
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/var/lib/myapp
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
DeviceAllow=/dev/myaccel rw
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
```
- `DynamicUser=yes` gives a transient uid and state dir (`StateDirectory=myapp`); combine
  with `StateDirectory=`/`CacheDirectory=` instead of hand-picked paths.
- Never `Type=forking` unless the binary insists on double-forking → c-processes-and-signals.

## sd_notify and watchdog
```c
#include <systemd/sd-daemon.h>
sd_notify(0, "READY=1");                       /* after init, before accepting work */
for (;;) { sd_notify(0, "WATCHDOG=1"); work(); }  /* at least every WatchdogSec/2 */
sd_notify(0, "STOPPING=1");                    /* optional progress on shutdown */
```
- Link `libsystemd` (`pkg-config libsystemd`) or fall back to writing the datagram to
  `$NOTIFY_SOCKET` yourself when the target lacks it.
- A missed watchdog deadline is a **restart**, not a warning: only enable `WatchdogSec`
  when the ping comes from a thread that proves the service is alive, not a dumb timer.

## Socket activation
```ini
; myservice.socket
[Socket]
ListenStream=8080
Accept=no
[Install]
WantedBy=sockets.target
```
- In code: if `$LISTEN_FDS` (from `sd_listen_fds(0)`) is set, use fd `SD_LISTEN_FDS_START`
  instead of creating and binding a socket; `sd_is_socket(fd, ...)` validates the shape.
- `Accept=yes` spawns one process per connection (old inetd style); for a threaded server
  use `Accept=no` plus the normal accept loop → c-network-programming.

## journald and configuration
- Writing to stderr is captured by journald automatically — the zero-dependency path;
  `sd_journal_print` adds fields (priority, structured pairs) but is not required.
- `StandardOutput=journal` is the default; use `StandardOutput=append:/var/log/x` only when
  a consumer demands a plain file → c-logging-and-diagnostics.
- Config: read from `/etc/myapp/` plus a drop-in directory; ship defaults in `/usr/share`.
  Users override units with `systemctl edit` (drop-ins under `/etc/systemd/system/`), never
  by editing packaged files — document that.
- Reload semantics: `SIGHUP` re-reads config; log the applied values so `journalctl` shows
  what changed.

## Rules
- Never daemonize (fork/setsid) inside a systemd service; let systemd supervise.
- Never run as root "to start"; declare the exact `CapabilityBoundingSet` you need.
- Never bind privileged ports in code when socket activation or `AmbientCapabilities` works.
- Never let the watchdog ping come from a thread unrelated to real progress.
- Never edit packaged unit files in place; ship drop-ins or instruct `systemctl edit`.
- Always handle `SIGTERM` with a bounded drain shorter than `TimeoutStopSec`.

## Done when
- `systemd-analyze verify` passes and the unit starts, reloads, and stops cleanly under load.
- Killing the main process (`systemctl kill`) restarts it per `Restart=` and it rejoins its
  sockets/queues without manual steps.
- The process runs as a non-root user with `NoNewPrivileges` and the declared capabilities
  only (`systemctl show -p ExecMainStatus` plus a `capsh --print`-style check in CI).
- `journalctl -u <svc>` shows READY=1 timing, reload confirmations, and a clean status=0
  exit on stop.
- A `.socket` unit (if used) starts the service on first connection, verified by stopping
  the service and connecting.
