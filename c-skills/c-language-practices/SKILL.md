---
name: c-language-practices
description: Use when writing or reviewing C code for idiomatic, portable style at a chosen standard. Covers declarations and scoping, const and restrict discipline, header hygiene, C11 C17 and C23 feature availability, naming and style conventions. Not for module and translation-unit boundaries (see c-code-organization), pointer ownership (see c-pointers-and-memory), formatting tool configuration (see c-formatting-and-linting).
---

# C Language Practices

## Scope
In: the project's standard choice and feature floor, declaration placement and initialization, `const` and `restrict` discipline, file-scope linkage, implicit-conversion hygiene, the `sizeof` idiom, statement and brace policy, `goto` for cleanup, naming and prefix rules for public symbols, include-what-you-use hygiene, upgrading legacy constructs.
Out (see other skills): translation-unit and header structure, `extern` and one-definition rules → c-code-organization; allocation and pointer ownership → c-pointers-and-memory; formatter and lint tool configuration → c-formatting-and-linting; strict aliasing, signed overflow, and other UB deep dives → c-undefined-behavior-and-portability; integer type selection and layout → c-types-and-data-representation; macro authoring mechanics → c-preprocessor-and-macros; cleanup-ladder and error-taxonomy design → c-error-handling; mandated rule sets and waivers → c-coding-standards.

C only; C++-specific guidance is out of scope for this area.
## Workflow
1. **Fix the standard before writing code.** Record one standard in the build and one `__STDC_VERSION__` expectation in the docs; every feature decision below keys off it.
2. **Declare at the point of use**, initialized, one declaration per line. Reject top-of-block declaration clusters and uninitialized locals.
3. **Qualify pointer parameters**: `const` wherever the callee only reads, `restrict` only where the caller guarantees non-overlap.
4. **Shrink linkage**: add `static` to every file-scope function and object that no public header declares.
5. **Remove implicit conversions**: sizes and counts are `size_t`; every narrowing conversion is an explicit cast next to the check that bounds it.
6. **Name public symbols** with the project prefix from the Naming section; confirm no exported symbol collides with a standard identifier.
7. **Verify**: compile with `-std=<chosen> -pedantic -Wall -Wextra -Wconversion`, then grep the diff against the Rules list.

## Choosing the standard
| Standard | Flag | `__STDC_VERSION__` | Earliest realistic toolchain | Use when |
|---|---|---|---|---|
| C11 | `-std=c11` | `201112L` | GCC 4.6, Clang 3.1, MSVC 2019 16.8 | **Default.** Adds `_Static_assert`, `_Generic`, anonymous structs, `_Noreturn` |
| C17 | `-std=c17` | `201710L` | GCC 8, Clang 6, MSVC 2019 16.8 | Strict-conformance builds; adds no features over C11 |
| C23 | `-std=c23` | `202311L` | GCC 14, Clang 18, MSVC partial | Only when the toolchain floor is verified: `nullptr`, `bool` as a keyword, `auto`, `constexpr`, `[[nodiscard]]`, `#embed` |

- Gate optional features with feature-test macros (`__STDC_VERSION__ >= 202311L`), never with compiler-version guesses; macro mechanics → c-preprocessor-and-macros.
- One standard per build: a single flag set by the build system, no per-file overrides → c-compiler-linker-usage.

## Declarations, const, and restrict
- Declare at the point of use and initialize in the same statement: `size_t i = 0;`, `struct Buf *b = NULL;`. An uninitialized local needs a comment saying why.
- `const` reads right-to-left: `const char *s` (caller's data, read-only here), `char * const p`, `const char *const *pp`. Default to `const` on every input pointer and on file-scope lookup tables.
- `restrict` is a promise to the compiler, not a check: use it on parameters of functions that write through two pointers the caller guarantees do not overlap (copy-like APIs). A wrong promise is UB → c-undefined-behavior-and-portability.
- Never define or call a function without a prototype: write `int open_session(void)`, not `int open_session()`.

## Linkage and header hygiene
- Every file-scope symbol that no public header declares is `static` — functions and data alike. A non-`static` internal symbol is a collision bug, not an optimization hint.
- Keep file-scope constants `static const` (or an `enum` for small integers) in the one translation unit that uses them.
- Include what you use: each header includes everything it needs to parse alone and nothing more; never include a source file. Structure, forward declarations, and `extern` discipline → c-code-organization.
- Guard names are the include path in caps: `PROJECT_SRC_MODULE_H`. Guard syntax choices → c-preprocessor-and-macros.

## Conversions and sizeof
```c
struct Conn *c = malloc(n * sizeof *c);   /* not sizeof(struct Conn) */
struct Conn *p = calloc(n, sizeof *p);    /* calloc zeroes and bounds-checks n*size */
```
- Use `sizeof *ptr` (or `sizeof(*ptr)`) so the expression tracks a type change; naming the type in allocation code is a stale-type bug waiting to happen.
- Loop counters that index arrays are `size_t`; comparing a signed counter against `strlen(s)` is a signed/unsigned bug — call `strlen` once into a `size_t`.
- Narrowing assignments are explicit casts placed next to the range check that makes them safe. Build with `-Wconversion` and fix the warnings instead of casting them away. Integer overflow as UB → c-undefined-behavior-and-portability; type selection → c-types-and-data-representation.

## Statements, braces, and goto
- One statement per line; no comma-chained declarations and no assignments chained into conditions.
- Braces on every `if`/`else`/`for`/`while`/`do` body, including single-statement bodies: dangling-else bugs are cheaper to prevent than to find. Brace placement and whitespace mechanics → c-formatting-and-linting.
- `goto` is allowed for exactly one purpose: a single cleanup ladder at the end of a function, labels named `err_*` or `out_*`, unwinding in reverse acquisition order. Never a forward jump into a block, never to skip validation. Ladder design → c-error-handling.
- No assignment inside a condition, with one accepted exception: `while ((c = getchar()) != EOF)`, parenthesized.

## Naming
- Public symbols carry a project prefix: `widget_` for functions, globals, and macros (`widget_create`, `WIDGET_MAX_NAME`). No unprefixed public symbol, ever — it is the linker's only collision defense. Interface-level naming → c-api-design.
- Functions and variables use `lower_snake_case`; macros and enum constants use `UPPER_SNAKE_CASE`; struct tags are lowercase nouns (`struct widget`).
- Add a `typedef` ending in `_t` only for opaque public types, not for every struct.
- File-scope statics may take an `s_` prefix when a file holds many; pick one convention per project and keep it.
- Never claim identifiers reserved to the implementation: a leading `_` followed by a capital, any `__`, or a standard name at file scope (`_exit`, `size_t`).

## Modernize this
| Legacy construct | Replace with | Needs |
|---|---|---|
| `int f() { ... }` definition | `int f(void)` | any |
| `#define TRUE 1`, `int` flags | `bool` from `<stdbool.h>` | C99 |
| `(struct T *)malloc(n * sizeof(struct T))` | `struct T *p = malloc(n * sizeof *p);` — no cast in C | any |
| `register int i;` | drop `register` | removed in C23 |
| K&R definition with parameters declared after the name | prototype-style definition | any |
| `sprintf(buf, ...)` and `strcat(buf, x)` | `snprintf` and sized copies → c-strings-and-buffers | any |
| `typedef unsigned char byte;` | `uint8_t` → c-types-and-data-representation | C99 |
| Guard macro with an ad-hoc name | path-derived guard macro | any |
| `assert(i++ < n)` | assertion with no side effects | any |
| `atexit` chains over global teardown | one cleanup ladder → c-error-handling | any |

## Rules
- One C standard per project, recorded in the build and the README; never override it per file.
- Never call or define a function through an unprototyped declaration; every parameter list names its parameters or `void`.
- Never leave a file-scope symbol non-`static` when no public header declares it.
- Never write `restrict` without a caller-side non-overlap guarantee, and never on a parameter that aliases by design.
- Never allocate with `sizeof(<Type>)` while the destination pointer is in scope; use `sizeof *p`.
- Never rely on an implicit narrowing conversion; explicit cast plus range check, or fix the types.
- Never use `goto` except for the single cleanup ladder, and never into or across a block scope.
- Never export a public symbol without the project prefix; never claim a reserved identifier.
- Every `if`/`else`/`for`/`while` body is braced; one statement per line.

## Done when
- The build compiles with `-std=<chosen> -pedantic -Wall -Wextra -Wconversion` and no new warnings, and a `_Static_assert` on `__STDC_VERSION__` matches the recorded standard.
- Grep of changed files finds no definition written as `int f() {`, no `sizeof(struct` inside an allocation call, no `register`, no `sprintf`/`strcpy`/`strcat`.
- Every new file-scope symbol is either declared in a public header with the project prefix or marked `static`.
- Every new input pointer parameter is `const`-qualified, or a comment states why not.
- Each new function that acquires more than one resource has exactly one cleanup ladder and no other `goto`.
