---
name: c-strings-and-buffers
description: Use when handling strings and buffers with explicit bounds. Covers sized copies and formatting, snprintf sizing, termination, length-pair APIs, wide and multibyte UTF-8 handling, string building and reuse. Not for file streams (see c-file-and-stream-io), allocation ownership (see c-pointers-and-memory), untrusted-input hardening (see c-secure-coding).
---

# Strings and Buffers

## Scope
In: sized copies and formatting, snprintf two-pass sizing and truncation checks, termination rules, length-pair (pointer plus length) APIs, mem-family versus str-family choice, off-by-one and embedded-NUL handling, incremental string building with a cursor, UTF-8 validation and length without wchar_t.
Out (see other skills): file streams and stdio buffering → c-file-and-stream-io; malloc/realloc ownership and growth → c-pointers-and-memory; untrusted-input policy and banned-call hardening → c-secure-coding.

## Workflow
1. **Decide the representation.** Text that is parsed, split, or searched carries an explicit `(ptr, len)` pair; NUL termination marks the end of storage, never the source of truth. Keep NUL-terminated `char *` only at boundaries that require it (POSIX calls, printf).
2. **Pick the copy or format call** from the replacement table; never reach for `strcpy`, `strcat`, `sprintf`, or `gets`.
3. **Size formatting with snprintf** using the two-pass pattern, and always check the return value for truncation.
4. **Build incrementally** with the buffer writer struct whenever more than two pieces are concatenated; the remaining-space invariant replaces per-call arithmetic.
5. **Treat UTF-8 as bytes.** Validate with continuation-byte rules; never assume a `strlen` result is a character count.
6. **Verify**: every copy and format site has a checked bound; run under ASan with inputs of exactly `cap - 1`, `cap`, and `cap + 1` bytes, including inputs containing embedded NULs.

## Sized copies: what replaces each banned call
| Banned | Why it fails | Replacement |
|---|---|---|
| `strcpy(d, s)` | writes past the end of `d` when `s` is long | `snprintf(d, cap, "%s", s)`, or `memcpy` of `min(len, cap - 1)` plus an explicit terminator |
| `strcat(d, s)` | same, and it rescans `d` from the start each time | buffer writer below, or `snprintf` at the cursor |
| `sprintf` | unbounded output | `snprintf` with the real capacity and a return-value check |
| `gets` | no bound exists; removed from the language | `fgets(buf, cap, stdin)` |
| `strncpy(d, s, n)` | does **not** terminate when `strlen(s) >= n`, and zero-pads the rest of `d` | `strlcpy` where available (BSD, macOS, glibc ≥ 2.38) or a small shim; otherwise `memcpy` plus explicit terminator |

`strncpy` traps: a truncated copy leaves the destination unterminated, so every call site needs its own terminator line or it is a latent overrun; the zero-padding also makes it needlessly slow for large buffers.

## snprintf sizing and the truncation check
`snprintf` returns the length the output **would have had**, excluding the NUL. Truncation is `n < 0 || (size_t)n >= cap`.
```c
int len = snprintf(NULL, 0, "%s=%d", key, val);      /* pass 1: measure */
if (len < 0) return -1;
char *buf = malloc((size_t)len + 1);                 /* ownership: c-pointers-and-memory */
if (!buf) return -1;
if (snprintf(buf, (size_t)len + 1, "%s=%d", key, val) != len) return -1;  /* pass 2 */
```
- Fixed-buffer one-pass form: `int n = snprintf(buf, cap, ...); if (n < 0 || (size_t)n >= cap) grow_or_fail();`
- `snprintf(NULL, 0, ...)` is the only portable way to measure formatted length; never estimate by summing `strlen` results — format widths are not additive.
- The pass-2 `!= len` check is not redundant: it catches a value that changed between passes or a broken implementation.

## mem-family versus str-family: use the length you already have
- When the length is known, use `memchr`, `memcmp`, `memcpy`, `memmove` — the str-family stops at the first NUL, so embedded NULs silently truncate scans and comparisons.
- Searching a slice for a delimiter: `memchr(p + i, sep, len - i)`, never `strchr` on a slice that may not be terminated.
- `memcmp(a, b, n)` compares exactly `n` bytes; against a NUL-terminated string, compare lengths first, then `memcmp` — otherwise a longer buffer sharing the same prefix compares equal and terminator differences are missed.
- Off-by-one rule: `cap` bytes of storage hold `cap - 1` characters; an append of `n` bytes is legal only when `used + n + 1 <= cap`.

## Buffer writer: incremental building with an invariant
Keep `len` (bytes written) and `cap` (total) with the invariant `buf[len] == '\0'` whenever `cap > 0`. Every append fails instead of writing past the cursor.
```c
typedef struct { char *buf; size_t cap; size_t len; } Buf;

static bool buf_add(Buf *b, const char *s, size_t n) {
    if (n + 1 > b->cap - b->len) return false;   /* keep room for the NUL */
    memcpy(b->buf + b->len, s, n);
    b->len += n;
    b->buf[b->len] = '\0';
    return true;
}
#define buf_puts(b, s) buf_add((b), (s), strlen(s))
```
- Reuse one writer per output string instead of repeated `realloc` plus `strcat`; when the final size is unknown, grow by doubling (growth and ownership → c-pointers-and-memory).
- On failure the buffer keeps its previous valid content, so callers can report partial state safely.

## UTF-8 without wchar_t
- Text is bytes: `strlen` counts bytes, not characters, and reports 0 for data whose first byte is NUL; codepoint counts require decoding.
- Byte classes: `0x00-7F` ASCII; `0xC2-DF` starts two bytes, `0xE0-EF` three, `0xF0-F4` four; every continuation byte satisfies `(b & 0xC0) == 0x80`. Reject overlong forms, encoded surrogates (`ED A0..BF`), and values above U+10FFFF.
- Validate with a small decoder returning consumed length or -1; do not use `mbstowcs`/`wchar_t` — it is locale-dependent and `wchar_t` is 16 bits on Windows.
- Truncate at sequence boundaries: cut at the last byte with `(b & 0xC0) != 0x80` at or below the limit so half a character is never emitted.

## Rules
- Never use `strcpy`, `strcat`, `sprintf`, `gets`, or bare `strncpy`; use the replacements in the table.
- Never trust `strlen` as a bound on data whose length is not already known; scan with `memchr` over the buffer size.
- Every `snprintf` call site checks the return value for truncation; no unchecked formatted writes.
- Prefer `(ptr, len)` pairs internally; terminate only at boundaries and document which side owns the terminator.
- Never append `n` bytes without checking `n + 1 <= cap - used`; the terminator's room is part of every bound.
- Never use `memcmp` as a substitute for `strcmp` on NUL-terminated strings, or the reverse on length-pair slices.

## Done when
- `grep -nE 'strcpy|strcat|sprintf|gets\(|strncpy'` over the changed code returns nothing except documented shims.
- Every formatted write checks the `snprintf` return value and every copy has a checked bound.
- ASan passes with inputs of `cap - 1`, `cap`, and `cap + 1` bytes and with inputs containing embedded NULs.
- UTF-8 paths reject overlong, surrogate, and truncated sequences in unit tests.
