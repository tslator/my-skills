---
name: c-error-handling
description: Use when designing failure reporting and cleanup in C. Covers return-code taxonomies, errno usage and limits, goto unwind ladders, cleanup ordering, thread-safe error state, propagating versus reporting, fatal versus recoverable split. Not for input validation policy (see c-secure-coding), assertions and logging design (see c-logging-and-diagnostics), interactive diagnosis (see c-debugging).
---

# Error Handling

## Scope
In: how a function reports failure, how resources unwind on failure, how far a failure
travels before it is reported, and how callers are told what they must do.
Out (see other skills): rejecting untrusted input → c-secure-coding, log levels and
assertion policy → c-logging-and-diagnostics, post-mortem of a crash → c-debugging,
allocation ownership rules → c-pointers-and-memory, language rules behind a fault →
c-undefined-behavior-and-portability.

C only; C++-specific guidance is out of scope for this area.
## Workflow
1. **Classify the failure domain first.** Ask: can the caller do anything about it?
   Recoverable → return a code. Programmer mistake → assert and abort. Environmental
   (out of memory, disk full) → return a code and let the top level decide.
2. **Pick one convention per interface and write it in the header.** Table below; never
   mix conventions inside one module.
3. **Order cleanup before writing it.** List every acquisition in the function, then
   unwind in strict reverse order. Write the `goto` ladder first, the happy path second.
4. **Propagate with context, report once.** Each frame either adds information and
   returns, or reports and stops. Two frames reporting the same failure is a bug.
5. **Verify**: every early return has a matching cleanup path, and a fault-injection test
   exists for each allocation that can fail. See c-unit-testing for the seam pattern.

## Choosing the return convention
| Interface shape | Convention | Notes |
|---|---|---|
| Internal static helper | `int` 0 / negative errno, or a module enum | Cheapest; document which |
| Public library function | Module-specific enum (`MY_ERR_NOENT`, …) | Never leak bare errno across a library boundary |
| POSIX-style API the caller expects | `-1` plus `errno` | Only when the ecosystem demands it |
| Constructor-like returning a pointer | `NULL` plus out-param or documented `errno` | Say which in the header |
| Anything in a signal handler | No allocation, no libc, set a flag | See c-processes-and-signals |

## errno discipline
- Set `errno` only on failure; never clear it for the caller.
- Read `errno` immediately after the failing call — a later libc call overwrites it.
- `EINTR` is not a failure: restart the call. Wrap it once (`TEMP_FAILURE_RETRY`-style)
  rather than scattering `while (n == -1 && errno == EINTR)`.
- Do not translate `errno` into strings inside a library; return the code and let the
  application format it.

## The unwind ladder
```c
int load_config(const char *path, config *out)
{
    int         rc = -ENOMEM;
    char       *buf = NULL;
    FILE       *f   = fopen(path, "rb");
    if (!f) return -errno;

    buf = malloc(BUF_SIZE);            /* acquisition 2 */
    if (!buf) goto out_file;
    if (read_all(f, buf) < 0) { rc = -EIO; goto out_buf; }
    rc = parse(buf, out);              /* only the happy path touches *out */

out_buf: free(buf);
out_file: fclose(f);
    return rc;
}
```
Labels are ordered reverse to acquisition, one label per resource, and no label is
shared by two different states. A function with more than about five resources gets
split instead of growing its ladder.

## Reporting versus propagating
- Leaf and library code: return codes, no printing.
- `main`, the daemon entry point, or the command handler: report once, with the
  operation, the target (path, fd, host), and the code, then choose exit status.
- Exit codes are an interface: document them in the tool's usage text and keep 0
  success, 1 usage, 2 runtime failure unless the project already says otherwise.
- Fatal paths must flush logs and release locks before aborting; prefer
  `abort()` over `exit()` after a detected corruption so a core survives.

## Rules
- Never ignore a return value: cast to `void` with a comment when ignoring is correct.
- Never return a pointer and an error code from the same call without documenting both.
- Never `longjmp` across a frame that owns resources; unwind with `goto` instead.
- Never report the same error twice on one call path.
- Every allocation failure path must be reachable in a test (fault-injection seam).
- Public error codes are API: adding a value is fine, renumbering is a breaking change.

## Done when
- Each public function's header comment states its failure convention and error set.
- Every function with more than one acquisition has a reverse-ordered cleanup ladder.
- A fault-injection test fails each allocation and I/O call at least once, with no leaks
  reported by the sanitizer run in c-sanitizers-and-runtime-checks.
- Exactly one place in the binary prints or logs a given failure.
