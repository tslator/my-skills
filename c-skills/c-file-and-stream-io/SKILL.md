---
name: c-file-and-stream-io
description: Use when reading or writing files through the portable standard library. Covers fopen and fclose, text versus binary mode, buffering and flush, fseeko and ftello, large file support, temporary files, path portability. Not for POSIX open and file-descriptor APIs (see c-posix-and-syscalls), buffer sizing (see c-strings-and-buffers), Windows CRT specifics (see c-windows-msvc-portability).
---

# File and Stream IO

## Scope
In: the portable `stdio.h` layer — `fopen`/`freopen`/`fdopen` and mode strings, error-versus-EOF discipline, buffering and flush points, the `fread`/`fwrite`/`fgets`/`fgetc`/`fseek` contracts, formatted IO hardening, and the decision rule for when stdio is the wrong tool.
Out (see other skills): POSIX descriptors, `open`/`read`/`write`/`mmap`/`fsync` and file locking → c-posix-and-syscalls; path handling and directory-traversal hardening → c-secure-coding; formatting strings into memory → c-strings-and-buffers; untrusted-input policy → c-secure-coding; SIGPIPE and signal handling → c-processes-and-signals; Windows CRT and newline specifics → c-windows-msvc-portability.

## Workflow
1. **Pick the mode string** from the table below: `b` for any non-text data, `e` in any program that forks or execs, `x` whenever silently overwriting an existing path is a bug or a security hole.
2. **Read and write** through the per-call contracts (item counts, NUL termination, `int` for EOF) — never infer success from a call "not crashing".
3. **Check errors at the right place**: `ferror` after loops, `fclose` on every write stream whose data matters, `errno` only where the function documents it.
4. **Manage buffering explicitly** only where needed: `setvbuf` before the first operation, `fflush(NULL)` before any `fork`.
5. **Verify**: truncate the input mid-record, feed non-numeric text where a number is expected, fill the disk (or point at a closed pipe), and confirm every failure is reported rather than swallowed.

## Mode strings
| Mode | read | write | creates | truncates | initial position |
|---|---|---|---|---|---|
| `r` | yes | no | no (must exist) | no | start |
| `w` | no | yes | yes | yes | start |
| `a` | no | yes | yes | no | start; every write goes to the end |
| `r+` | yes | yes | no (must exist) | no | start |
| `w+` | yes | yes | yes | yes | start |
| `a+` | yes | yes | yes | no | start; reads move with `fseek`, writes always append |

- The `a` rule: even after `fseek`, the next write repositions to the end first. That is why `r+` plus a seek to `SEEK_END` is not equivalent to `a` — concurrent appenders stay safe with `a`.
- `b` (binary): POSIX treats text and binary identically; on Windows `b` disables newline translation, so it is the only portable way to read binary data. Use it for everything that is not human-edited text.
- `x` (C11): exclusive create — fail if the file already exists; the portable-ish answer to `O_EXCL`. Use it for any path you did not choose yourself.
- `e` (C11): close-on-exec — the descriptor does not leak into exec'd children. Use it whenever the program forks or execs.
- `freopen(path, mode, stdin)` redirects a standard stream in place; `fdopen(fd, mode)` wraps a POSIX descriptor in a stream (descriptor ownership → c-posix-and-syscalls).
- Temporary files: `tmpfile()` is the only portable option (opens binary, deletes on close); for a named temp file use `mkstemp` (POSIX) → c-posix-and-syscalls.
- In `r+`/`w+`/`a+` modes you may not switch from output to input (or back) without an intervening `fflush` or `fseek` — the behaviour is undefined otherwise.

## Errors, EOF, and close
- `ferror(f)` and `feof(f)` are separate flags, and `feof` is only true after a read actually hit the end. The classic bug is treating a short `fscanf` return as EOF without checking: a parse error ("not a number") then loops forever or silently stops.
- `clearerr(f)` resets both flags so a stream stays usable after a handled error.
- `errno` is only meaningful for functions that document setting it (`fopen`, `rename`). For stream operations use `ferror`; the `errno` value may be stale from an unrelated call.
- `stderr` is unbuffered by default (C requires at least that its output is not held): error messages appear even when buffered `stdout` output is lost — write fatal diagnostics to `stderr`.
- `fclose` can fail: buffered data is flushed at close, so a full-disk or I/O error surfaces there, not at the `fwrite`.
```c
if (fclose(f) != 0) { /* report: buffered writes never reached the disk */ }
```
- `fflush(f)` makes buffered output visible before close (logs before a crash-prone section). `fflush` on an input stream is undefined behaviour (glibc discards buffered input — never rely on it).

## Buffering
| Kind | Macro | Behaviour |
|---|---|---|
| full | `_IOFBF` | flush when the buffer fills; default for files and pipes |
| line | `_IOLBF` | flush on each newline; default for a tty |
| none | `_IONBF` | unbuffered; every call is a syscall |

- `setvbuf(f, buf, mode, size)` must be called before any other operation on the stream; after the first read or write it is ignored or fails.
- The default (block-buffered on a file or pipe) is why output "disappears" on a crash: the tail was still in the buffer.
- `fflush(NULL)` flushes every open output stream — call it before `fork`, or `fork`-then-`_exit`, or the child duplicates the buffered bytes and prints them twice.

## Read and write contracts
- `fread`/`fwrite` return **item count, not bytes**. A short count means EOF or error: `size_t n = fread(buf, size, want, f); if (n < want && ferror(f)) goto io_error;` — do not multiply back to bytes and assume a partial read is truncation.
- `fgets(buf, cap, f)` always NUL-terminates and reads at most `cap - 1` bytes. Strip the trailing `\n` (absent at EOF or on a full buffer); when a line is longer than the buffer, the rest leaks into the next read — detect the missing newline and drain to end-of-line before continuing.
- `fgetc`/`getchar` return `int`, not `char`: `char c; while ((c = getchar()) != EOF)` is an infinite loop because `EOF` (`-1`) may be unrepresentable in `char`. Declare `int c;`. `ungetc(c, f)` pushes back exactly one character.
- `fseek`/`ftell`/`rewind` move the position. Check them: `fseek` returns nonzero and `ftell` returns `-1L` on failure. On text streams `ftell` returns an opaque value: only `0` or a value previously returned by `ftell` is valid with `SEEK_SET`; arithmetic on it is not portable. `fseeko`/`ftello` (POSIX) are the large-file answer → c-posix-and-syscalls.
- `rewind(f)` also **clears the error flag**, silently discarding a pending error; use `fseek(f, 0, SEEK_SET)` when you want to seek without resetting `ferror`/`feof`.
- Truncating or pre-growing a file has no portable stdio call (`ftruncate` is POSIX) → c-posix-and-syscalls.

## Formatted IO
- Check `fscanf`'s return value against the number of expected conversions; a mismatch is EOF **or** a parse error — call `feof`/`ferror` to tell them apart.
- Always bound string conversions: `%31s` for a 32-byte buffer, exactly as with `scanf`.
- `%ms` (glibc extension) makes the library allocate the string — you must `free` it (ownership → c-pointers-and-memory).
- For anything untrusted, prefer `fgets` + `sscanf`/`strtol`: one bounded line at a time, parse errors isolated → c-secure-coding, c-strings-and-buffers.
- `getline` (POSIX) is the ergonomic line reader — it grows a malloc'd buffer and returns the length; you must `free` it → c-posix-and-syscalls.

## Failure modes that matter
- Partial `fwrite` on a full disk or interrupted call: short item count with `ferror` set; retry or fail, never assume the whole record landed.
- `ENOSPC` from a full disk usually surfaces only at flush or close, not at the write — one more reason to check `fclose`.
- Large files: on 32-bit builds `ftell`/`fseek` overflow past 2 GiB unless the build defines `_FILE_OFFSET_BITS=64`; the portable stdio API has no 64-bit seek of its own → c-posix-and-syscalls.
- Writing to a closed pipe raises `SIGPIPE` (default: terminate) or `EPIPE` if the signal is blocked → c-processes-and-signals.
- `stdin`/`stdout` may be a pipe, not a tty: buffering changes (block instead of line) and prompts appear out of order. Check `isatty` only for UX decisions, never to change program behaviour.
- Text-mode newline translation on Windows turns `\n` into `\r\n` on write and back on read; use `b` whenever bytes must survive unchanged → c-windows-msvc-portability.

## When stdio is the wrong tool
- Many small writes on a huge file, or whole-file random access: `write`/`mmap` → c-posix-and-syscalls.
- Durability: `fflush` moves bytes to the kernel, not to the platter — `fsync` after `fflush` → c-posix-and-syscalls.
- Sharing a buffer with a descriptor, or lock-free concurrent appends (`O_APPEND` `write`): → c-posix-and-syscalls.

## Rules
- Never open without `e` in a program that forks or execs; never create a file at an untrusted path without `x`.
- Never skip the `fclose`/`fflush` check on a write stream whose data matters; a successful `fwrite` proves nothing.
- Never store `fgetc`/`getchar` results in a `char`; the EOF test must be on an `int`.
- Never call `setvbuf` after the first operation on the stream, and never `fork` without `fflush(NULL)` first.
- Never use `fscanf` `%s` without a field width; prefer `fgets` + `sscanf`/`strtol` for untrusted input.
- Never treat a short `fread`/`fwrite`/`fscanf` return as EOF without checking `ferror`.

## Done when
- Every `fopen` call site uses a mode from the table: `b` for non-text, `e` in forking programs, `x` for exclusive create.
- Every write stream's `fclose` return value is checked and reported.
- No `char` variable receives `fgetc`/`getchar`; no loop terminates on `feof` alone.
- `setvbuf` (if used) precedes all IO; `fflush(NULL)` precedes every `fork`.
- Untrusted input is read with `fgets` (long lines drained) and parsed with `sscanf`/`strtol`, not `fscanf`.
