---
name: c-secure-coding
description: Use when handling untrusted input or reducing exploit surface in source. Covers bounds checking, integer truncation and overflow traps, format-string safety, command and path injection, unsafe libc calls and their replacements, TOCTOU and temporary files, secret handling in memory. Not for compiler and linker hardening flags (see c-binary-hardening), cryptographic library usage (see c-crypto-usage), sanitizer builds (see c-sanitizers-and-runtime-checks).
---

# Secure Coding Against Untrusted Input

## Scope
In: the input-handling contract, integer truncation and overflow at allocation, unsafe libc calls and their bounded replacements, format-string safety, path and command injection, TOCTOU and temporary files, secret handling in memory, environment and locale trust.
Out (see other skills): hardening flags and exploit mitigations → c-binary-hardening; crypto library usage → c-crypto-usage; sanitizer build matrices → c-sanitizers-and-runtime-checks; UB as a correctness problem rather than an attack → c-undefined-behavior-and-portability; buffer mechanics and snprintf sizing → c-strings-and-buffers; failure reporting and unwind order → c-error-handling.

The framing that separates this from correctness work: untrusted input is **adversarial, not merely wrong**. A malformed field was chosen by someone who will iterate on it, so "the parser survived" is not the bar — the bar is that every reject path is cheaper to reach than every accept path.

## Workflow
1. **Name the trust boundary**: sockets, files, argv, environment, IPC, shared memory, config. Fix a maximum record size at the boundary and enforce it there, not in the parser behind it.
2. **Validate length before type**: check a declared length against the bytes actually available before any cast or parse; a length that only becomes valid after conversion is already broken.
3. **Validate before allocation**: no `malloc`/`calloc` argument may come from the wire unchecked — apply the `SIZE_MAX / size` guard and prefer `calloc`.
4. **Reject, never clamp**: clamping turns a hostile record into a short one that passes every later check. Return an error and drop the input (c-error-handling).
5. **Replace the banned calls** from the table at the boundary, then grep for them so regressions are mechanical to catch.
6. **Verify**: fuzz each boundary function (c-fuzz-testing) with seeds at 0, 1, cap-1, cap, cap+1 and the 2^31/2^32 sizes under ASan/UBSan (c-sanitizers-and-runtime-checks); confirm build mitigations separately (c-binary-hardening).

## Integer handling on the wire
```c
ssize_t got = read(fd, hdr, sizeof hdr);
if (got != (ssize_t)sizeof hdr) return -EIO;  /* 0 is EOF, -1 is errno: neither is data */
size_t len = (size_t)got;                     /* cast only after the sign check */

uint16_t n = (uint16_t)hdr.len;               /* narrowing: 0x00010000 becomes 0 */
if (count == 0 || count > SIZE_MAX / size) return -ENOMEM;
void *p = calloc(count, size);                /* calloc also rejects count*size overflow */

if (len == SIZE_MAX) return -EMSGSIZE;        /* the +1 that wraps to 0 */
char *s = malloc(len + 1);
```
- `if (n < 0)` on a `size_t` is a constant false — the compiler knows it, and so does the attacker. Keep sizes unsigned end-to-end and test signedness where a signed value enters (c-types-and-data-representation).
- `if (len > sizeof buf)` with `int len` converts `len` to `size_t`, so `-1` becomes `SIZE_MAX` and passes. Reject negatives first, then compare.

## Banned calls and their replacements
| Banned | Why it fails | Replacement |
|---|---|---|
| `strcpy` / `strcat` | no bound on the source | `snprintf(d, cap, "%s", s)`; append at a cursor (c-strings-and-buffers) |
| `sprintf` | unbounded output | `snprintf`, then `if (n < 0 || (size_t)n >= cap) fail();` |
| `gets` | no bound exists; removed in C11 | `fgets(buf, cap, f)`, treating a missing newline as truncation |
| `scanf("%s", buf)` | unbounded field width | `fgets` + `sscanf(..., "%63s", tok)` — the width is a literal `cap - 1` |
| `alloca(n)` | nothing returns NULL to check; a huge `n` walks the stack pointer past the guard page | `malloc`, or a fixed array with a checked bound |

## Format strings are write primitives
```c
printf(buf);                /* wrong: %s reads a pointer out of attacker data, %n writes */
printf("%s", buf);          /* right */
syslog(LOG_INFO, buf);      /* still a format string */
fprintf(logf, fmt);         /* fmt read from a config file: same bug */
```
- The rule covers every printf-family prototype: `snprintf`, `fprintf`, `dprintf`, `asprintf`, `err`, `warn`, `errx`. Give your own wrappers `__attribute__((format(printf, 1, 2)))` so the compiler enforces it.
- Build with `-Wformat -Wformat-security -Wformat-nonliteral`. glibc refuses `%n` in a non-literal format under `-D_FORTIFY_SOURCE=3`; that is a backstop, not a fix (c-binary-hardening).

## Commands and paths
```c
/* Wrong: the shell re-reads the string, so ; | & ` $( ) and newline are payload */
snprintf(cmd, sizeof cmd, "convert %s out.png", name); system(cmd);

/* Right: no shell, argv is an array, absolute path so PATH is irrelevant */
char *argv[] = { "/usr/bin/convert", name, "out.png", NULL };
posix_spawn(&pid, "/usr/bin/convert", NULL, NULL, argv, envp);
```
- `execlp`/`execvp` search `PATH`, which the attacker may own; use `execv`/`execle` with an absolute path and an explicit `envp`.
- An argv array does not stop **option injection**: reject arguments starting with `-`, or pass `--` before user data.
- Traversal: reject an embedded NUL (`memchr` over the real length), a leading `/`, and any component that is empty, `.` or `..`; then `openat(root_fd, rel, O_RDONLY | O_NOFOLLOW)` so a symlink fails instead of escaping.
- `realpath` plus a prefix check is the fallback: require `strncmp(r, base, blen) == 0 && r[blen] == '/'`, otherwise `/srv/uploads-evil` passes a `/srv/uploads` test.
- For deep trees, walk component by component with `openat(dirfd, comp, O_PATH | O_NOFOLLOW)` and `O_DIRECTORY` on intermediates, so a mid-path symlink cannot redirect the rest.

## TOCTOU and temporary files
| Race | Window | Fix |
|---|---|---|
| `access()` then `open()` | path swap between the calls | just `open` and let the kernel decide, or `faccessat(dirfd, name, mode, AT_EACCESS)` |
| `stat()` then `open()` | symlink swap | `open` first, then `fstat` on the fd you got |
| `/tmp/app.lock` | a pre-created symlink pointing at `/etc/shadow` | `mkstemp` (template ends `XXXXXX`, mode 0600) or `open(p, O_CREAT \| O_EXCL \| O_NOFOLLOW, 0600)` |
| read a user-writable file, then act | content swap after the read | `flock` the fd before reading |

`mkstemp` hands back an fd, not just a name; for directories use `mkdtemp`, never a name you invented. In setuid code, open files **after** dropping privileges with `setresuid`.

## Secrets in memory
```c
explicit_bzero(key, sizeof key);   /* glibc >= 2.25, BSD, musl: never optimized out */
OPENSSL_cleanse(key, sizeof key);  /* portable fallback, also a barrier on MSVC */
```
- A plain `memset(p, 0, n)` before `free(p)` is dead-store eliminated: the compiler proves the bytes are never read again. `explicit_bzero` is specified not to be removed; a `volatile char *` loop is the hand-rolled version.
- `mlock` key buffers so they never reach swap (raise `RLIMIT_MEMLOCK` first) and `madvise(MADV_DONTDUMP, ...)` to keep them out of core dumps.
- Zero-on-free discipline: route every secret allocation through `secret_free()` that cleanses then frees, so `grep -n free` exposes the exceptions.
- Never route a secret through a formatter — no `%s`, `strerror`, `perror`, or `assert` text — and never pass it in argv or `getenv`: both are readable in `/proc/<pid>/cmdline`. Use an inherited fd or stdin.

## Environment and locale trust
- setuid/setgid programs call `clearenv()`, or at least `unsetenv` for `LD_PRELOAD`, `LD_LIBRARY_PATH`, `LD_AUDIT`, `GLOBIGNORE`, `IFS`, `PATH`, `LOCPATH`, `TZ` and `TERMINFO_DIRS`, before the first `exec`, `dlopen`, or locale call.
- Use `secure_getenv` instead of `getenv` in privileged code: it returns NULL when the process runs with elevated privileges.
- Check `geteuid() == getuid()` wherever the code assumes it is unprivileged; a setuid binary that forgets this runs the unprivileged path as root.
- Before `exec`, build `envp` explicitly instead of passing `environ`, so nothing unwanted is inherited (c-processes-and-signals).
- Call `setlocale(LC_ALL, "C")` at entry or use `uselocale`: a user `LC_NUMERIC` makes `scanf("%lf")` comma-based and silently truncates numbers at the decimal point.

## Three layers, not one
Source fixes here remove the bug; build hardening (c-binary-hardening) makes a surviving bug hard to exploit; sanitizers and fuzzing (c-sanitizers-and-runtime-checks, c-fuzz-testing) find the bugs you did not think of. All three are required: ASLR and `-D_FORTIFY_SOURCE=3` do not fix a logic bug, and a clean fuzz run over a harness that never passes `..` proves nothing about path handling.

## Rules
- Never pass a non-literal as the format of any printf-family, `syslog`, `err` or `warn` call.
- Never build a shell command string; use `posix_spawn`/`execv` with an argv array and an absolute path.
- Never allocate from a length that has not been checked against both the remaining input and `SIZE_MAX / size`.
- Never clamp an out-of-range field; reject it with an error code.
- Never `access` or `stat` a path you are about to `open`; open first, then use `fstat` and fd-relative calls.
- Never clear a secret with `memset`, and never format, log, or `strerror` one.
- Never `alloca` with an untrusted size, and never `execlp` or `execvp` from a privileged program.
- Never trust `environ` in a setuid program: sanitize before `exec`, `dlopen`, or `setlocale`.

## Done when
- `grep -nE '\b(strcpy|strcat|sprintf|gets|tmpnam|mktemp|alloca|system|popen|execlp|execvp)\b'` over the tree returns nothing but documented exceptions.
- Every printf-family call site has a literal format, and `-Wformat -Wformat-security -Wformat-nonliteral` is enabled and clean.
- Every allocation from wire data is preceded by a length check and an overflow guard; a test feeding `count`/`size` pairs around `SIZE_MAX` gets `ENOMEM`, not a crash.
- Each boundary function has a fuzz target whose corpus contains 0, 1, cap-1, cap, cap+1 and 2^31/2^32 sized inputs (c-fuzz-testing).
- No `access`/`stat`-then-`open` pair remains and every temporary file comes from `mkstemp` or `mkdtemp`; `grep -n memset` shows no plain clear of a secret buffer, and every secret path ends in `secret_free`.
