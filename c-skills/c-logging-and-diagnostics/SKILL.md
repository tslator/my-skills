---
name: c-logging-and-diagnostics
description: Use when adding diagnostic output to C programs. Covers log levels and formats, structured fields and correlation ids, cost of a disabled log, assert design and NDEBUG, crash handlers and stack dumps, log rotation and sinks, signal-safe constraints. Not for interactive debugging (see c-debugging), kernel printk rules (see c-kernel-debugging-tracing), embedded UART and ITM channels (see c-embedded-debugging).
---

# Logging and Diagnostics

## Scope
In: what a program says about itself at runtime — levels, formats, structured fields,
sinks, rotation, assertions, and crash reporting.
Out (see other skills): interactive fault diagnosis → c-debugging, kernel `printk` and
dynamic debug → c-kernel-debugging-tracing, UART/ITM channels on a target →
c-embedded-debugging, exit-code and error-propagation policy → c-error-handling, systemd
journal integration → c-system-services.

## Workflow
1. **Decide the audience per level** and write it down: `ERROR` means a human must act,
   `WARN` means degraded but working, `INFO` is lifecycle (start, stop, config reload),
   `DEBUG` is developer detail, `TRACE` is per-message internals.
2. **Log the operation, the target, and the code** — never just "failed":
   `log_error("open", .path = path, .err = errno)` beats `perror("open")`.
3. **Make a disabled log cost one comparison.** Check the level before formatting anything;
   a disabled `TRACE` that still builds a string is a performance bug (see
   c-performance-optimization).
4. **Give every request or transaction a correlation id** and put it on every line it
   produces, so interleaved logs from concurrent work can be separated.
5. **Choose the sink by deployment**: stderr for containers and systemd, `journald` via
   `sd_journal_print` when it exists, a rotating file only when something else does not
   already rotate it.
6. **Verify**: at the default level the log answers "what failed and why" in under ten
   lines, and `--log-level=debug` answers "what happened" without filling the disk.

## Levels, formats, and the disabled-log cost
```c
typedef enum { LOG_ERR, LOG_WARN, LOG_INFO, LOG_DBG, LOG_TRACE } log_level;
extern log_level g_log_level;          /* set once from config, read-only afterwards */

#define LOG_AT(lvl, fmt, ...)                                        \
    do {                                                             \
        if ((lvl) <= g_log_level)                                   \
            log_emit((lvl), __func__, __LINE__, fmt, ##__VA_ARGS__);\
    } while (0)
```
The `if` is the whole cost when the level is off: no `vsnprintf`, no syscalls, no lock.
Never write `log_debug(expensive_stringify(x))` — pass the raw values, or guard the call.

Two formats, one program:
- **Human** (`ISO-8601 with ms  LEVEL  pid  func:line  message`) for a developer's terminal.
- **Structured** (one JSON object per line: `ts`, `level`, `logger`, `msg`, plus fields)
  for anything shipped. Never mix them in one stream, and never parse the human format.

Fields worth standardizing: `ts`, `level`, `logger`, `msg`, `cid` (correlation id), `pid`,
`tid`, and the operation-specific ones (`path`, `fd`, `host`, `code`). Keep the field set
small and stable; a log schema that changes every release is unqueryable.

## Assertions
- `assert()` documents a programmer's contract, not a runtime error: it must be impossible
  to trigger with valid input from an untrusted source (that is input validation — see
  c-secure-coding).
- `NDEBUG` removes assertions, so an assertion must never contain a side effect
  (`assert(i++ < n)` changes behaviour when disabled).
- Ship two macros and be explicit about which is which: `assert` for debug-only contracts,
  a never-compiled-out `CHECK_ABORT()` for invariants whose violation means memory is
  already corrupt.
- Never use `assert` for resource-acquisition failures (malloc, open): those are recoverable
  and belong in the error path (see c-error-handling).

## Crash reporting
```c
static void crash_handler(int sig)
{
    char buf[128];
    int  n = snprintf(buf, sizeof buf, "fatal: signal %d\n", sig);
    if (write(STDERR_FILENO, buf, (size_t)n) < 0) { /* nothing left to do */ }
    _exit(128 + sig);          /* do not return into a corrupted process */
}
```
- A signal handler may call only async-signal-safe functions: `write`, `_exit`,
  `signal`, `clock_gettime`. No `malloc`, no `printf`, no logging framework, no locks —
  the handler may have interrupted the very code that owns them.
- Re-raise with the default handler after writing, so the core dump still happens:
  `signal(sig, SIG_DFL); raise(sig);`
- Prefer letting the OS capture the core (`ulimit -c`, `coredumpctl`) over in-process stack
  dumps; install a handler only to add context the core cannot show (version, request id).
- Flush or `fsync` logs before an intentional abort when the last lines matter.

## Sinks and rotation
- Never open a log file with a growing name and no bound; if you must write files, rotate on
  size and keep a fixed count, or hand the file descriptor to `logrotate`/`journald` and let
  the system do it.
- A log write must never block the request path indefinitely: for a daemon, write to a
  bounded in-process queue drained by one thread, and drop with a counted "N lines dropped"
  message when full rather than stalling.
- Reopen on `SIGHUP` (or `USR1`) so rotation without restart works, and log at startup which
  level and sink are active — the first line of every log should say what would have been
  logged.
- Never log secrets, tokens, passwords, or full payloads of untrusted input; truncate and
  hash instead.

## Rules
- Never call the formatting path when the level is disabled; the level test comes first.
- Never log from a signal handler except with async-signal-safe calls, and never log a
  lock-protected buffer from one.
- Never put a side effect inside `assert`.
- Never log at a level the operator cannot change at runtime (signal, config reload, or
  `journalctl`-side filtering) for a long-running service.
- Never log unbounded attacker-controlled data; cap the length.
- Never leave `TRACE` output enabled in a default build, and never remove a diagnostic that
  is the only evidence for a class of field failure.

## Done when
- The default level produces fewer than ten lines for a typical failure and names the
  operation, target, and error code.
- Every log call site's level is checked before formatting (verified by reading the macro).
- Structured output is one JSON object per line with a stable field set, and a correlation id
  ties one transaction's lines together.
- A crash writes a signal line, re-raises for the core dump, and uses only async-signal-safe
  functions.
- Log rotation is handled (by the program or by the system) and reopens on signal.
