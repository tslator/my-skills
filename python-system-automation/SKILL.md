---
name: python-system-automation
description: Use when automating operating-system tasks and invoking external processes. Covers subprocess safety, shlex, cron/systemd units, file watching, os/shutil operations, privilege considerations. Not for user-facing CLIs (see python-command-line-applications), application workers (see python-background-jobs).
---

# Python System Automation

## Scope
In: safe subprocess invocation, shell quoting, cron/systemd unit authoring, file watching, os/shutil filesystem work, privilege minimization.
Out (see other skills): user-facing CLI UX → python-command-line-applications; application work queues → python-background-jobs; exception design → python-error-handling; atomic file writes → python-file-and-object-storage.

## Workflow
1. **Subprocess safety, always:** list args (never `shell=True`), capture output, set a timeout, handle non-zero exit explicitly. If a shell feature is genuinely required, `shlex.quote()` every interpolation and justify it in a comment.
2. **Choose the call:** `subprocess.run` for wait-and-collect; `Popen` only for streaming/interactive, used as a context manager so pipes close. Locate executables with `shutil.which` — never hardcode paths.
3. **Filesystem work is `pathlib` first** (`mkdir(parents=True, exist_ok=True)`, `glob`, `read_text`); `shutil` for trees. **Guard recursive deletes** (snippet below) — an empty or root-derived path passed to `rmtree` is the classic incident. Check free space before large copies.
4. **Cron for simple schedules:** absolute paths, explicit `PATH`, output redirected or logged (cron mail is a dead letter), `flock -n` against overlap, timezone stated — cron is host-local. Prefer **systemd timers** when you need catch-up (`Persistent=true`), resource limits, or journald logging.
5. **systemd units:** one process per service; `ExecStart` is an absolute path to the venv binary; `Restart=on-failure` with `RestartSec`; dedicated unprivileged `User=` plus hardening (`NoNewPrivileges`, `ProtectSystem=strict` + `ReadWritePaths`). Run `systemd-analyze verify` before deploying.
6. **Privilege is minimal:** never call `sudo` from a script — grant the specific capability instead (`AmbientCapabilities=`, group membership). Secrets come from the environment or a credential store, never world-readable unit files or crontabs (see python-application-security).
7. **File watching:** polling on `mtime` for portability; `watchdog` for event-driven needs, with debouncing (editors and rsync fire bursts). Handle the vanished-mid-processing race — a watch event is a hint, not a guarantee.
8. **Verify**: scripts run against `tmp_path` sandbox trees in tests; the subprocess wrapper is tested on success/failure/timeout fakes; unit files pass `systemd-analyze verify`; cron lines are reviewed for absolute paths and `PATH`.

## Subprocess wrapper
```python
def run(cmd: list[str], *, timeout: int = 60, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:                       # never ignore non-zero
        raise RuntimeError(f"{cmd[0]} exit {r.returncode}: {r.stderr[:500]}")
    return r
```

## Recursive-delete guard
```python
target = (ROOT / subdir).resolve()
assert target.is_relative_to(ROOT.resolve()) and target != ROOT.resolve()
shutil.rmtree(target)
```

## Hardened service + timer
```ini
# sync.service                          # sync.timer
[Service]                               [Timer]
ExecStart=/srv/app/.venv/bin/sync       OnCalendar=*-*-* 02:30:00
User=svc-sync                           Persistent=true
NoNewPrivileges=true                    [Install]
ProtectSystem=strict                    WantedBy=timers.target
ReadWritePaths=/srv/data
Restart=on-failure
```

## Cron line (when cron is right)
```cron
PATH=/usr/local/bin:/usr/bin:/bin
30 2 * * * flock -n /run/lock/sync.lock /srv/app/.venv/bin/sync >> /var/log/sync.log 2>&1
```

## Rules
- No `shell=True` without a justified comment and `shlex.quote` on every interpolation.
- No subprocess call without a timeout; no non-zero exit ignored.
- No recursive delete without the root-prefix assertion.
- No `sudo` inside scripts; capabilities granted per-need instead.
- Cron jobs carry absolute paths, explicit `PATH`, and `flock` overlap protection.

## Done when
- Every subprocess call goes through the wrapper (timeout, capture, checked exit).
- Delete guards present on all recursive removals; scripts tested against sandbox trees.
- Unit files pass `systemd-analyze verify`; timers/cron lines reviewed for catch-up and PATH.
- Runtime user is dedicated and unprivileged; no secrets in unit files or crontabs.
