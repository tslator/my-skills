---
name: c-undefined-behavior-and-portability
description: Use when code may rely on undefined, unspecified, or implementation-defined behavior. Covers sequence points, strict aliasing and type punning, signed overflow, unaligned access, representation differences, compiler and platform variance, UBSan triage. Not for adversarial-input defense (see c-secure-coding), sanitizer build flags (see c-sanitizers-and-runtime-checks), Windows specifics (see c-windows-msvc-portability).
---

# Undefined Behavior and Portability

## Scope
In: recognizing code whose behavior the compiler is allowed to invent, and writing the
same logic so it means the same thing on every target.
Out (see other skills): defending against hostile input → c-secure-coding, choosing
sanitizer build flags → c-sanitizers-and-runtime-checks, CRT and toolchain differences on
Windows → c-windows-msvc-portability, integer type selection →
c-types-and-data-representation.

C only; C++-specific guidance is out of scope for this area.
## Workflow
1. **Classify each suspicious construct** before "fixing" it: undefined behavior (anything
   may happen, the compiler may assume it never happens), unspecified behavior (a choice is
   made, which one is not documented), implementation-defined behavior (documented by the
   target). Only the first lets the compiler delete your code.
2. **Run the UBSan build over the test suite** and treat every report as a real defect, not
   a warning to silence. See c-sanitizers-and-runtime-checks for the build matrix.
3. **Fix the cause, not the symptom.** Adding `volatile` to make a warning disappear is
   worse than the original bug; rewrite the expression so the ordering or the type is
   explicit.
4. **Re-check after optimization changes.** A bug invisible at `-O0` routinely appears only
   at `-O2`, and LTO can expose cross-file aliasing violations. Re-run the suite at every
   optimization level CI uses.
5. **Record the portability assumptions** the project makes (two's complement, IEEE
   floating point, 8-bit `char`, little-endian wire format) in one document, and enforce
   them with `_Static_assert` rather than prose.

## The high-frequency list
| Construct | Why it breaks | Fix |
|---|---|---|
| `a[i] = i++` , `f(i, i++)` | No sequencing between the read and the write | Split into two statements |
| Signed overflow (`n * 2`, `n + 1`) | Compiler assumes it never happens; loop-invariant hoisting then inverts the test | Use a wider or unsigned type, or check before the operation |
| Type punning through incompatible pointers | Strict aliasing: the compiler may reorder loads and stores | `memcpy`, or a `union` (implementation-defined but well-defined in practice on GCC/Clang) |
| Dereferencing a misaligned pointer | Traps on ARM/MIPS, silently slower on x86 | Copy through `memcpy`, or use alignment attributes |
| `restrict` that overlaps | License to assume no aliasing, then wrong codegen | Only mark pointers that truly do not overlap |
| Uninitialized read, use after free, out-of-bounds index | Undefined, and sanitizers only find what runs | Fix plus a test that reaches it (see c-unit-testing) |
| `va_arg` with the wrong type | Undefined | Pass an explicit type tag or use a struct |
| Shifting by >= width, or shifting a negative signed value | Undefined | Use unsigned operands and mask the shift count |
| Returning a pointer to a local | Dangling | Return by value, or take a caller-owned buffer |
| `sizeof` on a function-pointer cast to `void *` | Implementation-defined | Keep the pointer types distinct |

## Strict aliasing in practice
```c
/* Wrong: the compiler may keep a cached copy of the float. */
uint32_t bits = *(uint32_t *)&f;

/* Right: a byte-wise copy the optimizer collapses to a move. */
uint32_t bits;
memcpy(&bits, &f, sizeof bits);
```
`-fno-strict-aliasing` is a workaround for a third-party tree you cannot edit, not a project
setting: it costs real optimizations in everything you build.

## Signed overflow and size arithmetic
- Overflow checks must happen **before** the operation, in a type that cannot overflow:
  `if (n > SIZE_MAX / sizeof *v) return -ENOMEM;`
- `size_t` for sizes, `ptrdiff_t` for differences; mixing them with `int` is where the
  silent wrap happens (see c-types-and-data-representation).
- `-fwrapv` makes signed overflow wrap, but it changes code quality and it is not a
  substitute for fixing the arithmetic. Use it only where a legacy algorithm depends on
  wraparound and say so in the build file.

## Representation and layout assumptions
```c
_Static_assert(sizeof(long) == 8, "this module assumes LP64");
_Static_assert(CHAR_BIT == 8, "byte-oriented protocol framing");
_Static_assert(-1 >> 1 == -1, "arithmetic shift required");
```
- Endianness and alignment are implementation-defined: serialize explicitly, never dump a
  struct image (see c-types-and-data-representation).
- Bitfield layout, argument evaluation order, and struct padding are all
  implementation-defined: never persist or transmit them.
- Function pointers and object pointers are not interchangeable; `dlsym` results need an
  explicit cast and a documented signature (see c-dynamic-loading-plugins).

## Triage rules for a UBSan report
1. Read the report top to bottom: it names the file, line, and the exact operation.
2. Reproduce at the smallest optimization level that still shows it, then at `-O2`.
3. Decide: reachable in production, or only reachable from a test? Both are defects; only
   the first is urgent.
4. Fix, then add a test case that would have caught it. A sanitizer finding with no test is
   a regression waiting to return.
5. Suppress only with a written justification in the suppression file, naming the compiler
   version and the reason.

## Rules
- Never write an expression that modifies a scalar twice without a sequence point between.
- Never cast a pointer to a wider-aligned type without proving alignment.
- Never rely on signed overflow wrapping, on `char` being signed, or on `int` being 32 bits.
- Never use `-fno-strict-aliasing` or `-fwrapv` to hide a finding in code you own.
- Never mark a pointer `restrict` unless the caller can guarantee non-overlap.
- Never leave a UBSan suppression without a compiler version and a reason.
- Never assume IEEE or LP64 in silence — assert it or remove the assumption.

## Done when
- A UBSan build of the test suite reports zero findings, and the suppression file is empty
  or contains only justified entries.
- Every portability assumption is enforced by a `_Static_assert` or removed.
- The suite passes at `-O0`, `-O2`, and with LTO enabled.
- No pointer cast in the tree changes alignment or provenance without a comment naming the
  guarantee it relies on.
