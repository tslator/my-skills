---
name: c-api-design
description: Use when designing a library interface other code depends on. Covers minimal surface, opaque types, handle patterns, ownership documented per call, error conventions, naming and symbol prefixes, source and ABI versioning strategy. Not for internal module structure (see c-code-organization), symbol visibility mechanics (see c-libraries-and-packaging), release policy (see c-release-and-versioning).
---

# API Design

The deliverable is an interface you can still ship in five years: every exported
symbol is a permanent contract until you pay for an ABI break.

## Scope
In: the public header as the contract — export surface size, opaque handles,
per-call ownership, one error convention, symbol prefixes, source-version
macros, deprecation mechanics, callback contracts, struct evolution.
C only; C++-specific guidance is out of scope for this area.
Out (see other skills): internal module structure → c-code-organization,
visibility and packaging mechanics → c-libraries-and-packaging, soname and
release policy → c-release-and-versioning, the C ABI seam to other languages →
c-language-interop, UB and layout rules → c-undefined-behavior-and-portability.

## Workflow
1. **Count the exports before writing them**: every export is permanent until an ABI
   break, so prefer three functions you can grow over thirty you must freeze.
2. **Hide every type behind a handle**: struct body in the .c file, forward declaration in the header.
3. **Write the ownership line into each declaration's comment** before the
   implementation: who allocates, who frees, borrow or transfer.
4. **Pick exactly one error convention for the whole library** and state it in the
   header prologue; reject any change that introduces a second one.
5. **Prefix every public symbol** with `libfoo_` behind a `LIBFOO_API` macro so
   visibility stays one switch (mechanics: c-libraries-and-packaging).
6. **Decide the version story before the first release**: additive changes are minor,
   layout or signature changes major.
7. **Verify**: build the example against the installed header, then confirm
   `nm -D --defined-only libfoo.so | grep -v libfoo_` prints nothing.

## Opaque types and handles
```c
typedef struct libfoo_foo libfoo_foo;                     /* layout is private */
LIBFOO_API libfoo_foo *libfoo_foo_new(const char *name);  /* caller owns */
LIBFOO_API void        libfoo_foo_free(libfoo_foo *f);    /* NULL-safe */
LIBFOO_API const char *libfoo_foo_name(const libfoo_foo *f); /* borrowed */
```
The struct body lives in the .c file: callers cannot `sizeof`, copy, or touch a
field, so the layout may change in any release without recompiling them — the ABI
stability the handle buys. A struct exposed in a header is frozen forever: field
order, size, and padding become the contract.

## Ownership, documented per call
- `borrow`: valid only for the call (or until the object is freed); the caller keeps
  ownership. `transfer`: ownership moves — a returned pointer must be released with
  the matching `libfoo_*_free`; a sink parameter means the library now frees it.
- Never mix allocators across the boundary: library allocations are released by a
  library function, never by the caller's `free`.

## Error conventions
Pick one per library and never mix:

| Convention | Shape | Use when |
|---|---|---|
| negative errno | `int libfoo_open(...)` returns `0` or `-ENOENT` | default; thread-safe, cheap to check |
| `-1` + `errno` | POSIX-style return | thin wrappers over syscalls |
| out-param + enum | `libfoo_status libfoo_parse(const char *s, libfoo_foo **out)` | rich error info, no errno collision |

Status codes, not death: never `exit` or `abort` on a recoverable input error;
reserve `assert` for programmer bugs and say so in the header.

## Naming and symbol prefixes
```c
#define LIBFOO_API __attribute__((visibility("default")))  /* dllexport/dllimport on Windows */
```
Every public symbol: `LIBFOO_API` plus the `libfoo_` prefix, module segment after
it (`libfoo_net_connect`). Unprefixed generic names (`init`, `parse`) collide with
other libraries and the user's own objects at link time; the prefix is C's only namespace.

## Versioning and struct evolution
Source macros answer "can I compile against this?"; the ABI soname answers "can
last year's binary still link?" — they move independently (policy: c-release-and-versioning).
```c
#define LIBFOO_VERSION_MAJOR 2
#define LIBFOO_VERSION_MINOR 1
#define LIBFOO_VERSION_PATCH 0
#define LIBFOO_CHECK_VERSION(maj, min) /* major > maj || (major == maj && minor >= min) */
```
- Adding a function or enum member: minor bump. Changing a signature, struct
  layout, or macro value: major bump.
- If a struct must be public (rare), version it: the caller sets a `size` field
  or calls `libfoo_foo_init()` on a zeroed struct, the library reads only fields
  inside the recorded size, and reserved padding lets a later major fill it.
- Deprecation: mark the old symbol `__attribute__((deprecated("use libfoo_parse2")))`,
  keep it exported and working for one full major release, and state the removal version.

## Callbacks
```c
/* Called on the caller's thread, holding no libfoo lock; re-entering libfoo from
 * the callback is allowed. name is borrowed; user_data is passed back unchanged. */
typedef void (*libfoo_event_cb)(const char *name, void *user_data);
LIBFOO_API int libfoo_set_callback(libfoo_foo *f, libfoo_event_cb cb, void *user_data);
```
- Always pass `void *user_data`; without it callers fall back to globals.
- Document the thread it runs on and the re-entrancy rule, in the header.
- Never require the caller to free something the library allocated inside the
  callback; pass borrowed pointers, with retain/release if data must outlive.

## Rules
- Never expose a struct definition in a public header without the size-field/padding scheme.
- Never export a symbol without the library prefix and the API macro.
- Never mix two error conventions in one library; never return an undocumented status.
- Never let a caller free library-owned memory, or free caller-owned memory without a documented transfer.
- Never remove or change a public symbol in a minor release; deprecate first, keep it one major.

## Done when
- The export list is written down, every symbol is justified, and `nm` shows only prefixed symbols.
- Every public declaration states ownership (borrow or transfer) and the single error convention.
- Version macros and `LIBFOO_CHECK_VERSION` exist, and the add-is-minor /
  layout-or-signature-is-major rule is written in the header or README.
- Every callback takes `user_data` and documents its thread and re-entrancy.
- Deprecated symbols carry the attribute and a stated removal version.
