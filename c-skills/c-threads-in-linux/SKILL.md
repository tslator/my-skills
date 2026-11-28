---
name: c-threads-in-linux
description: Use when using POSIX threads in Linux userspace. Covers pthread creation and joining, detach semantics, mutex and condvar choices, thread-local storage, cancellation pitfalls, CPU affinity and priority, naming for debuggers. Not for portable C11 threads (see c-concurrency-and-atomics), event-loop designs (see c-event-driven-io), kernel threading internals (see c-kernel-synchronization).
---

# Threads in Linux

## Scope
In: the Linux pthreads layer above portable C11 threads — creation and teardown, detach semantics,
mutex/condvar configuration, cancellation, scheduling and CPU placement, naming, observability.
Out (see other skills): memory orders and lock design → c-concurrency-and-atomics, RT latency budgets →
c-linux-realtime, signals and process lifecycle → c-processes-and-signals, kernel threading → c-kernel-synchronization.

## Workflow
1. **Create with a heap argument struct** the thread owns; never pass the address of a loop variable or a local.
2. **Choose join or detach at creation**: `pthread_join` collects the return value; with `pthread_detach`,
   free the argument inside the thread, not at join.
3. **Name each thread** with `pthread_setname_np` so it is findable in `ps -T` and `top -H`.
4. **Shut down cooperatively**: atomic stop flag (see c-concurrency-and-atomics) plus `pthread_cond_timedwait`.
5. **Verify**: `ps -T -p PID -o spid,comm,stat,wchan` shows each thread's name and parking place; a
   `futex_wait_queue_me` wchan means a mutex or condvar.

## Creation and teardown
```c
typedef struct { int id; job_t *job; } arg_t;            /* heap, thread-owned */
arg_t *a = malloc(sizeof *a); *a = (arg_t){ .id = i, .job = job };
pthread_create(&tids[i], attr, worker, a);              /* never &i from a loop */
void *worker(void *p) {
    arg_t *a = p;
    result_t *r = do_job(a->job); free(a);              /* detached: free here */
    return r;                                           /* or pthread_exit(r) */
}
```
- `pthread_join(tid, &retval)` reaps a joinable thread and returns the value from `return`/`pthread_exit`.
- `pthread_exit(rv)` can fire from a nested call; plain `return` cannot.
- Detached threads (`pthread_detach`, or `pthread_attr_setdetachstate` with `PTHREAD_CREATE_DETACHED`)
  free their own storage: if the only `free` sits after a join that never happens, the argument leaks.
- `pthread_atfork(prepare, parent, child)`: `fork` does not duplicate the other threads and only
  async-signal-safe code may run in the child — re-init locks in the child handler or fork+exec now.
- Thread-local storage: `_Thread_local` (or `__thread`) per thread; `pthread_key_create` only for destructors.

## Stacks and naming
- The default thread stack is 8 MiB of virtual address space (`ulimit -s`); hundreds of threads means
  gigabytes of VSZ, mmap pressure, and guard-page churn. Set `pthread_attr_setstacksize(&attr, 131072)`
  (≥ `PTHREAD_STACK_MIN`) for worker pools.
- `pthread_setname_np(tid, "worker-3")` is capped at 16 bytes including the NUL and shows in `ps -T`,
  `top -H`, and gdb; `pthread_getname_np(tid, buf, sizeof buf)` reads it back.

## Mutex and condvar configuration
- `pthread_mutexattr_settype`: `PTHREAD_MUTEX_ERRORCHECK` in debug builds (a self-deadlock returns
  `EDEADLK` instead of hanging); `PTHREAD_MUTEX_RECURSIVE` is a design smell — split the locked helper.
- `PTHREAD_MUTEX_INITIALIZER` suits static locks; `pthread_mutex_init` is required for runtime attributes,
  e.g. `pthread_mutexattr_setpshared` with `PTHREAD_PROCESS_SHARED` for mutexes in shared memory.
- `pthread_cond_wait` always sits in a `while` loop re-checking the predicate — spurious wakeups are legal.
- Deadlines: `pthread_condattr_setclock(&attr, CLOCK_MONOTONIC)` before `pthread_cond_init`, then
  `pthread_cond_timedwait` against `clock_gettime(CLOCK_MONOTONIC)`; never `CLOCK_REALTIME` — an NTP step breaks the deadline.
- `pthread_cond_broadcast` unless exactly one waiter can proceed; `signal` with a predicate two waiters
  could satisfy risks a lost wakeup. `pthread_once(&once, init)` covers lazy one-time init.

## Cancellation
```c
atomic_store(&stop, true); pthread_cond_broadcast(&cv);    /* preferred shutdown */
pthread_mutex_lock(&mtx);                                  /* worker side */
while (!atomic_load(&stop)) pthread_cond_timedwait(&cv, &mtx, &ts); /* CLOCK_MONOTONIC */
pthread_mutex_unlock(&mtx);
```
- `pthread_cancel` unwinds at cancellation points (`read`, `write`, `sleep`, ...) and can strand a held
  lock or exit mid-`malloc`; if it must stay, wrap critical sections in `pthread_setcancelstate(PTHREAD_CANCEL_DISABLE, &old)`.
- If cancellation is unavoidable, register `pthread_cleanup_push`/`pthread_cleanup_pop` handlers to
  release locks and free buffers; the pair must share one lexical scope.

## Scheduling and placement
| Policy | Use |
|---|---|
| `SCHED_OTHER` | default CFS, all normal work |
| `SCHED_FIFO` / `SCHED_RR` | RT priorities 1–99; needs `CAP_SYS_NICE` or `ulimit -r` |
| `SCHED_BATCH` / `SCHED_IDLE` | background work that yields to everything else |

- Set `pthread_attr_setschedpolicy` + `pthread_attr_setschedparam` before create (with
  `pthread_attr_setinheritsched(&attr, PTHREAD_EXPLICIT_SCHED)`), or `pthread_setschedparam` after;
  check the range with `sched_get_priority_min`/`sched_get_priority_max`.
- Pin with `pthread_setaffinity_np(tid, sizeof(cpu_set_t), &set)` after `CPU_ZERO`/`CPU_SET`; from
  outside: `taskset -c 2,3 -p TID`. A bounded worst-case latency is an RT design problem → c-linux-realtime.

## Observability
```bash
ps -T -p PID -o spid,comm,stat,wchan    # per thread: TID, name, state, kernel function
grep Threads /proc/PID/status           # thread count
cat /proc/PID/task/*/stat               # per-thread state, utime/stime
eu-stack -p PID                         # userspace stacks of a hung process, no debugger
gdb -p PID                              # (gdb) info threads; thread apply all bt
perf top -t TID                         # where one thread burns CPU
strace -f -e trace=futex -p PID         # lock contention: FUTEX_WAIT storms
```
- A wchan of `futex_wait_queue_me` means the thread is parked in the kernel on a mutex or condvar;
  `strace -f -e trace=futex` shows which futex address. On a deadlock, `thread apply all bt` first.

## Linux-specific failures
- A thread blocked in a cancellable `read` never sees the stop flag: poll with a timeout, or wake it
  with an `eventfd`/self-pipe (see c-event-driven-io).
- Signals such as `SIGCHLD` go to an arbitrary thread that does not block them: block signals in every
  thread and dedicate one `sigwait` thread (see c-processes-and-signals).
- `clone()` with `CLONE_VM` shares the address space with the caller — use it only when you can say
  exactly why `pthread_create` is not enough.
- `pthread_t` values are recycled after join; never use one as a map key for live state.

## Rules
- Never pass a loop variable's or stack local's address to `pthread_create`.
- Never call `pthread_cancel` on code you do not control; prefer a stop flag plus timed wait.
- Never use `CLOCK_REALTIME` for `pthread_cond_timedwait` deadlines.
- Never leave a joinable thread unjoined, and never join a detached thread.
- Never assume other threads exist after `fork`; re-init locks in the child or exec.
- Never pin threads for latency without a measured budget → c-linux-realtime.

## Done when
- Every thread is named, has a defined owner (a joiner or self-detached), and frees its own argument.
- Setting the stop flag makes every thread exit within the timeout, proven by `ps -T -p PID` shrinking.
- `ps -T -p PID -o spid,comm,stat,wchan` shows no thread parked unexpectedly in a futex.
- No `pthread_cancel` remains unless cleanup handlers cover every lock and allocation.
