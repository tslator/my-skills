---
name: c-processes-and-signals
description: Use when managing processes and signal delivery. Covers fork and exec patterns, wait and exit status, zombie handling, daemonization, signal masks and sigaction, async-signal-safe functions, self-pipe and signalfd, groups and sessions. Not for threading (see c-threads-in-linux), socket plumbing (see c-network-programming), systemd supervision (see c-system-services).
---

# Processes and Signals

## Scope
In: fork/exec/spawn, wait and exit status, zombies, sessions and daemonization, `sigaction`
and signal masks, async-signal-safety, self-pipe and `signalfd`.
Out (see other skills): threads and locking → c-threads-in-linux, socket setup →
c-network-programming, supervision by systemd → c-system-services, `O_CLOEXEC` fd hygiene →
c-posix-and-syscalls, RT signal latency budgets → c-linux-realtime.

## Workflow
1. **Prefer `posix_spawn` over hand-rolled fork/exec** when the child just runs another
   program: it avoids the fork-in-a-threaded-process trap and handles fd redirection with
   `posix_spawn_file_actions`.
2. **When forking by hand, keep the child minimal**: between `fork` and `exec` run only
   async-signal-safe calls (setuid, chdir, dup2, close, `_exit`) — the child holds the
   parent's locks and allocator state.
3. **Reap with `waitpid` and decode with the macros** (`WIFEXITED`/`WEXITSTATUS`,
   `WIFSIGNALED`/`WTERMSIG`); never read `status` directly. Unreaped children are zombies.
4. **Install handlers with `sigaction`, not `signal`**: pick `SA_RESTART` deliberately per
   signal, and block the signal while its handler is running unless you need reentry.
5. **Bridge signals into the event loop** with a self-pipe or `signalfd`; the handler then
   does nothing but write one byte → c-event-driven-io.
6. **Verify**: send each handled signal under `strace` and confirm the handler ran, the
   syscall resumed or failed with `EINTR` as designed, and no zombie remains.

## fork and exec
```c
pid_t pid = fork();
if (pid == 0) {                       /* child: async-signal-safe calls only */
    execv("/usr/bin/tool", argv);     /* or execve with a fresh environment */
    _exit(127);                       /* _exit, never exit: no parent atexit flush */
}
int status;
while (waitpid(pid, &status, 0) < 0 && errno == EINTR) { }
if (WIFSIGNALED(status)) handle(WTERMSIG(status));
```
- `fork` in a multithreaded process is a hazard: only async-signal-safe code may run before
  `exec`; `pthread_atfork` handlers are fragile — prefer `posix_spawn` there.
- The child inherits descriptors unless they are `O_CLOEXEC`; audit with
  `ls /proc/self/fd` before shipping a spawn path.
- `exit` flushes stdio and runs `atexit` — in a forked child that duplicates buffers and
  locks; the child's error path is `_exit`.

## Sessions and daemonizing
Classic daemon sequence: `fork` + parent `_exit` → `setsid()` → (optionally fork again to
prevent reacquiring a controlling terminal) → `chdir("/")` → `umask(022)` → redirect
stdin/out/err → write a pidfile under `LOCK_EX`.
Do not daemonize under systemd: `Type=forking` fights the supervisor → c-system-services.
Keep the classic path for init scripts and containers without an init.

## Signals
| Signal | Default | Notes for daemons |
|---|---|---|
| `SIGTERM` | terminate | the graceful-shutdown hook; set a flag or write the self-pipe |
| `SIGINT` | terminate | interactive Ctrl-C |
| `SIGPIPE` | **terminate** | ignore it (`SIG_IGN`) in any socket-writing program; write returns `EPIPE` |
| `SIGHUP` | terminate | reload-config convention; terminal hangup for foreground jobs |
| `SIGCHLD` | ignore | handler must loop `waitpid(..., WNOHANG)` until `-1/ECHILD` |
| `SIGSTOP`/`SIGKILL` | uncatchable | never design a protocol around them |

```c
static volatile sig_atomic_t got_term;          /* the only legal shared type here */
static void on_term(int sig) { (void)sig; got_term = 1; }
struct sigaction sa = { .sa_handler = on_term, .sa_flags = 0 };
sigemptyset(&sa.sa_mask);
sigaction(SIGTERM, &sa, NULL);
```
- The handler may call only **async-signal-safe** functions (malloc, printf, most stdio are
  NOT safe). Real work goes through the self-pipe or `signalfd`, never in the handler.
- `sigprocmask` blocks signals in the main thread; in threaded programs use
  `pthread_sigmask` and deliver all signals to one dedicated thread → c-threads-in-linux.
- A handler installed without `SA_RESTART` makes interrupted syscalls fail with `EINTR` —
  every blocking call site must then handle `EINTR` (see c-posix-and-syscalls).

## Rules
- Never call `exit` (or unsafe functions) between `fork` and `exec`.
- Never use `signal()` on POSIX targets; `sigaction` records flags and mask explicitly.
- Never allocate, log with stdio, or take a lock inside a signal handler.
- Never ignore `SIGPIPE` implicitly — set `SIG_IGN` or use `MSG_NOSIGNAL` explicitly.
- Always reap: a `SIGCHLD` handler that does not loop with `WNOHANG` leaks zombies.
- Never assume handler ordering or that a signal arrived once; `sig_atomic_t` flags may
  coalesce.

## Done when
- Every child is reaped: no zombies after a run that spawns and kills children repeatedly.
- Exit statuses are decoded with the `WIF*` macros and surfaced in logs.
- `SIGPIPE` is ignored or `MSG_NOSIGNAL` is used wherever sockets are written.
- Handlers contain only a `sig_atomic_t` store or a self-pipe write; grep proves it.
- A `strace` run shows each signal's intended disposition: resumed syscall or clean
  `EINTR` path, and the daemon (if any) survives its parent exit with no controlling tty.
