---
name: c-preprocessor-and-macros
description: Use when writing or reviewing macros, include guards, and conditional compilation. Covers function-like macros and parenthesization, include guards versus pragma once, feature-test macros, platform and version conditionals, X-macro tables, macro debugging. Not for build-time configuration (see c-build-system-selection), header and linkage structure (see c-code-organization).
---

# Preprocessor and Macros

## Scope
In: macro design and safety, include guards, feature-test and platform conditionals,
X-macro tables, and how to debug preprocessor output.
Out (see other skills): build-time option plumbing → c-build-system-selection, header
and linkage structure → c-code-organization, symbol visibility → c-libraries-and-packaging,
compiler flag selection → c-compiler-linker-usage.

## Workflow
1. **Ask whether a macro is the only option.** Prefer `static inline` functions and
   `const` objects; keep macros for the four cases they uniquely solve: token pasting
   and stringification, conditional compilation, container-of style pointer arithmetic,
   and per-call-site debugging context (`__FILE__`, `__LINE__`).
2. **Name it in caps and prefix it** with the project token so it cannot collide with a
   dependency's macro.
3. **Parenthesize everything**: every parameter use, and the whole body. Then wrap
   statement macros in `do { ... } while (0)` so a trailing semicolon cannot break an
   `if`/`else` chain.
4. **Guard every conditional block** with a positive feature-test macro, never a raw
   compiler-version guess. Define the feature macro in one place.
5. **Verify** by reading preprocessed output rather than reasoning about it:
   `gcc -E -P file.c`, `gcc -dM -E - < /dev/null` for the defined-macro set, and
   `-Wp,-MD,deps.d` for include tracking.

## Macro safety checklist
| Hazard | Fix |
|---|---|
| Argument evaluated twice (`MAX(i++, j)`) | Make it a `static inline` function |
| Missing parens around a parameter (`x * 2` with `x+1`) | `((x) * 2)` |
| Macro expands to a bare assignment used in a condition | Wrap in parens at the call site or return explicitly |
| Statement macro breaks `if (c) MACRO(); else` | `do { ... } while (0)` |
| Macro shadows a function name | Rename, or `#undef` before use |
| Variadic macro with zero args | Use `##__VA_ARGS__` (GNU) or require the first argument |
| `#define STR(x) #x` needs the value, not the token | Two-level: `#define STR_(x) #x` then `#define STR(x) STR_(x)` |

```c
/* Value-like macro: parens everywhere. */
#define ARRAY_COUNT(a) (sizeof(a) / sizeof((a)[0]))

/* Statement macro: do/while(0), no trailing semicolon at the call site. */
#define SET_BIT(p, n) do { (p) |= (1u << (n)); } while (0)

/* The one legitimate token-pasting use: recover the enclosing struct. */
#define container_of(ptr, type, member) \
    ((type *)((char *)(ptr) - offsetof(type, member)))
```

## Include guards
- Prefer `#pragma once` when the toolchain set is known to support it; otherwise use a
  guard macro `PROJECT_PATH_FILE_H` — path-prefixed, unique, and never reserved (no
  leading underscore).
- Exactly one guard per header, immediately after the banner comment, closed at the last
  line. A header whose guard is inside a conditional block is a bug.
- Guards do not remove the inclusion cost (the file is still opened and read); fix the
  dependency instead (see c-code-organization).

## Feature tests and conditionals
| Need | Use |
|---|---|
| Language standard features | `__STDC_VERSION__` (C11 `201112L`, C17 `201710L`, C23 `202311L`) |
| POSIX or GNU APIs | `#define _POSIX_C_SOURCE 200809L` / `_GNU_SOURCE` before any include, or `-D` on the command line |
| Compiler-specific attributes | `__has_attribute(...)`, `__has_builtin(...)`, `__has_include(...)` with a fallback |
| Platform differences | A project-defined macro (`PROJECT_HAS_EXPLICIT_BZERO`) set in one config header |

Rules for conditionals:
- Define feature macros in exactly one place; every other `#if` tests them.
- Test with `#if defined(X)` / `#if !defined(X)`, never `#ifdef` (a macro defined as `0`
  still passes `#ifdef`).
- Every `#else` branch must compile; put the alternate branch in a CI matrix.
- No conditional compilation inside expressions when a `static inline` function with two
  definitions would do — it type-checks both branches' callers.

## X-macro tables
One table, several expansions — error codes, enum plus name table, signal tables.

```c
#define PROJECT_ERROR_LIST(X) \
    X(OK,        "success")            \
    X(NOENT,     "no such entry")      \
    X(NOMEM,     "out of memory")

typedef enum {
#define X(name, msg) PROJECT_ERR_##name,
    PROJECT_ERROR_LIST(X)
#undef X
    PROJECT_ERR_COUNT
} project_err;

static const char *const project_err_msg[] = {
#define X(name, msg) [PROJECT_ERR_##name] = msg,
    PROJECT_ERROR_LIST(X)
#undef X
};
```
Keep the table in its own header, `#undef` the local `X` after every expansion, and never
let two expansions disagree about the row shape.

## Rules
- Never put a side effect in a macro argument you control; never document one.
- Never `#define` a name that is not prefixed with the project token, unless it is a
  standard feature-test macro.
- Never leave a commented-out `#if 0` block in committed code; delete it.
- Never rely on macro expansion order across headers; make each header self-contained.
- Never use the preprocessor for arithmetic a `const` expression or `static_assert` can
  express.
- Every `#if` block over ~10 lines names its condition and the build that compiles it.

## Done when
- Every function-like macro parenthesizes its parameters and uses `do { } while (0)` when
  it is a statement.
- `gcc -dM -E` output contains no unprefixed project macros, and no macro name collides
  with a libc or dependency symbol.
- Each conditional branch is compiled by at least one CI configuration.
- Preprocessed output for one translation unit was inspected for double evaluation.
