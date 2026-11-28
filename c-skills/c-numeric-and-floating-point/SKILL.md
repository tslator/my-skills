---
name: c-numeric-and-floating-point
description: Use when floating-point accuracy, rounding, or numeric representation matters. Covers IEEE-754 semantics, NaN and infinity handling, fenv rounding and exceptions, FMA, fast-math tradeoffs, fixed-point on DSP and MCU targets, math.h portability. Not for integer layout and endianness (see c-types-and-data-representation), overflow as undefined behavior (see c-undefined-behavior-and-portability), numerical speed work (see c-performance-optimization).
---

# Numeric and Floating-Point

## Scope
In: IEEE-754 format selection, `float.h` limits, comparison discipline, NaN/inf policy, `fenv.h` rounding and exceptions, FMA and fast-math tradeoffs, bit-reproducible output, `math.h` portability, fixed-point Q formats for FPU-less targets.
Out (see other skills): integer layout and endianness → c-types-and-data-representation, signed overflow as UB → c-undefined-behavior-and-portability, vectorising and speed work → c-performance-optimization, DSP toolchains on an MCU → c-microcontroller-fundamentals, error propagation at boundaries → c-error-handling, flag plumbing → c-compiler-linker-usage.

## Workflow
1. **Pick the format deliberately**: `double` unless memory or a hardware register forces `float`; check `sizeof(long double)` and `LDBL_MANT_DIG` before relying on extra precision.
2. **Validate at the boundary**: parse with `strtof`/`strtod`, check `endptr`, `errno`, and `isfinite` once at input, then let arithmetic propagate results downstream.
3. **Compare with a tolerance chosen by magnitude**: relative test away from zero, absolute floor near zero; `nextafter` when "exactly one representable step apart" is the real requirement.
4. **Decide the NaN/inf policy per interface**: reject at the boundary or propagate to the caller — never let a NaN fall through an `if (x > 0) ... else if (x <= 0) ...` chain.
5. **Keep `FE_TONEAREST`** unless an algorithm demands otherwise; if you change the rounding mode, restore it and test the runtime path, not a constant-folded one.
6. **Verify**: a tolerance suite covers near-zero, large-magnitude, NaN and inf inputs; if bit-identical output is required, pin compiler and flags and compare golden output with `%.17g` or `%a`.

## Formats and float.h
| Type | Format | What to check |
|---|---|---|
| `float` | binary32 | `FLT_MANT_DIG` 24, `FLT_DIG` 6, `FLT_EPSILON` 1.19e-7, `FLT_MIN` 1.18e-38 (smallest **normal**), `FLT_TRUE_MIN` 1.4e-45 (subnormal) |
| `double` | binary64 | `DBL_MANT_DIG` 53, `DBL_DIG` 15, `DBL_EPSILON` 2.22e-16, `DBL_MIN`, `DBL_TRUE_MIN` 4.94e-324 |
| `long double` | 80-bit x87 (`LDBL_MANT_DIG` 64), 128-bit on some powerpc/aarch64, **identical to `double` on MSVC** | `sizeof` and `LDBL_MANT_DIG` before use |

- `FLT_RADIX` (2 on any IEEE-754 target) plus `FLT_MANT_DIG` tell you whether a decimal value survives a store; round-trip printing needs `DECIMAL_DIG` (17 across binary32/binary64), or `FLT_DECIMAL_DIG`/`DBL_DECIMAL_DIG` per type. A decimal literal is a rounded binary value: `0.1 + 0.2 != 0.3` is **true**, because all three literals round — suffix literals (`0.1f`) so arithmetic stays in the type you asked for.

## Comparing floats
```c
/* math.h, stdbool.h */
static bool nearly_equal(double a, double b, double rel, double floor_abs) {
    if (isnan(a) || isnan(b)) return false;
    double d = fabs(a - b);
    return d <= fmax(floor_abs, rel * fmax(fabs(a), fabs(b)));
}
```
- Never `==` on computed floats. Scale the tolerance by `fmax(fabs(a), fabs(b))`, and keep the absolute floor so two values near 1e-300 are not judged by a relative test that underflows.
- The honest "one apart" unit is `nextafter(a, b)` (or `nextaftertoward`): ULP is not a fixed size, it halves at every binary exponent boundary; use `copysign`/`__builtin_copysign` to carry a sign through a magnitude-only comparison. Every NaN comparison is false — `x == NAN`, `x < NAN`, `x > NAN` all false — so a `>`/`<=` chain silently drops NaN into neither branch. `isnan`/`isinf`/`isfinite` are the only reliable tests; `x != x` works too but is fragile under contraction.

## NaN, infinity, and input validation
- `NAN` and `INFINITY` come from `math.h`; `INFINITY` may have type `float`, so assign it to the type you want. The default x87/SSE mask makes FP exceptions **non-trapping**: `0.0/0.0` yields a quiet NaN and execution continues. Signalling NaNs exist to trap, but that mask is off by default and the `NAN` macro is quiet.
- One policy per interface: **reject at the boundary** (validate, return an error per c-error-handling) or **propagate** (let NaN flow and check once at the end); mixing them hides bugs. To catch problems, poll with `feclearexcept`/`fetestexcept`, or tell the compiler traps matter with `-ffp-exception-behavior=maytrap` (or `strict`) so it will not reorder or fold operations that could trap. `feenableexcept` (glibc, `_GNU_SOURCE`) unmasks but is not portable; sanitiser coverage is covered by c-sanitizers-and-runtime-checks.

Rejecting at the boundary means validating once, at the gate (`strtof`/`strtold` for the other widths); validation happens **here only** — inside compute loops, NaN propagation is cheaper and safer than re-checking:
```c
/* errno.h, math.h, stdlib.h */
int parse_double(const char *s, double *out) {
    errno = 0;
    char *end;
    double v = strtod(s, &end);
    if (end == s || *end != '\0') return -1;   /* not a number, or trailing junk */
    if (errno == ERANGE) return -1;            /* underflow to 0 or overflow to inf */
    if (!isfinite(v)) return -1;               /* reject inf and NaN at the gate */
    *out = v;
    return 0;
}
```

## fenv.h: rounding and exceptions
```c
/* fenv.h */
#pragma STDC FENV_ACCESS ON          /* patchy support; MSVC ignores it */
int saved = fegetround();
fesetround(FE_TOWARDZERO);
/* interval arithmetic or explicit truncation here */
fesetround(saved);
```
- `FE_TONEAREST` is the default and what numerical analysis assumes; `FE_TOWARDZERO`, `FE_UPWARD`, `FE_DOWNWARD` are for interval work and explicit truncation. The compiler may constant-fold at the wrong rounding mode (MSVC ignores `fesetround` entirely), so a runtime change may not affect folded constants — test the runtime path.
- Exceptions are `FE_INVALID`, `FE_DIVBYZERO`, `FE_OVERFLOW`, `FE_UNDERFLOW`, `FE_INEXACT`; poll them around a region:
```c
feclearexcept(FE_ALL_EXCEPT);
double r = compute(x);
if (fetestexcept(FE_INVALID | FE_DIVBYZERO | FE_OVERFLOW)) return -EDOM;
```
- Clear-and-test around every operation is slower than bounding the input domain up front; checkpoint per call or per file, not in an inner loop.

## Optimisation flags, FMA, reproducibility
- `-ffast-math` is a bundle: `-fno-signed-zeros`, `-fassociative-math`, `-freciprocal-math`, `-funsafe-math-optimizations`, `-ffinite-math-only`, `-fno-math-errno`. It asserts no NaN/inf, permits reassociation, and turns `x/y` into a reciprocal multiply — enough to break compensated summation and to make `isinf` tests dead code. Prefer the narrow set that keeps NaN semantics instead: `-fno-math-errno` (drops errno bookkeeping, big win for `sqrt`), `-fno-signed-zeros` only if nothing branches on the sign of zero, `-funsafe-math-optimizations` alone with a numerical regression suite.
- FMA: GCC and Clang default to `-ffp-contract=fast`, so `a*b+c` becomes one fused instruction that **rounds once** and therefore differs from separate multiply and add. That is why a rebuild with another compiler or `-march` changes your last digits. Write `fma(a, b, c)` when you want fusion, use `-ffp-contract=off` when you do not, and `#pragma STDC FP_CONTRACT OFF` for the portable spelling (support varies).
- Same source with different `-O`, a different compiler, or a different `-march` can produce different last bits. If regression tests or scientific reproducibility need bit-identical output: pin compiler version and flags in the build, compare with `%.17g`/`%.17Lg` or hex floats (`%a`, exact bit pattern), and never compare float bytes across platforms.

## math.h portability
- `sqrt`/`pow`/`exp`/`log` need only be within a few ULP and are **not** required to be correctly rounded, so `pow(2.0, 0.5)` can differ between libm versions; golden-value tests carry a tolerance, never an exact match. Domain errors: `sqrt(-1.0)` returns NaN and `log(0.0)` returns -`HUGE_VAL`, both setting `errno` unless `-fno-math-errno` removed that — check the domain yourself instead of reading `errno`.
- Link with `-lm` on glibc; musl needs it too, and static links may need it repeated or in a `--start-group`. `M_PI` is an XSI/`_GNU_SOURCE` extension, not standard C: define it yourself or use `acos(-1.0)` in portable code.
- Since C99, `cos(x)` is a type-generic macro that picks `cosf`/`cosl` from the argument type, so a `float` argument silently calls `cosf`. Name the function explicitly when the format matters.

## Fixed point on FPU-less targets
- Use fixed point when there is no FPU, the cycle count must be deterministic, or the DSP library is integer-only. Store values as `int32_t`/`int64_t` with a **documented Q format** at every interface (Q15: 15 fractional bits, range [-1, 1)).
```c
#include <stdint.h>
static inline int32_t q15_mul(int32_t a, int32_t b) {
    int64_t p = (int64_t)a * b + (1 << 14);  /* widen, then round to nearest */
    int64_t r = p >> 15;
    if (r > INT32_MAX) return INT32_MAX;      /* saturate before narrowing */
    if (r < INT32_MIN) return INT32_MIN;
    return (int32_t)r;
}
```
- The trap is the intermediate product: `int32_t * int32_t` overflows in 32 bits, and signed overflow is UB (see c-undefined-behavior-and-portability) — widen to `int64_t` or use unsigned arithmetic before any shift or add. Right-shifting a negative signed value is arithmetic on every current target but implementation-defined before C23; shift an unsigned value if that matters to you.
- CMSIS-DSP `q15`/`q31` routines (`arm_mult_q15`, `arm_dot_prod_q31`) do the widening and saturation for you, and `__SSAT(x, 16)` clamps in one instruction on Cortex-M4/M33; the toolchain side belongs to c-microcontroller-fundamentals.

## Rules
- Never compare computed floats with `==` or `!=`; use a documented tolerance with an absolute floor, or `nextafter` for an exact one-step test. Never decide a possibly-NaN value with `>`/`<` alone; use `isnan`/`isinf`/`isfinite`.
- Never use `long double` for portable extra precision without checking `sizeof` and `LDBL_MANT_DIG`.
- Never enable `-ffast-math` project-wide; scope the narrow flags per file and record why.
- Never compare float bytes or golden text across platforms or toolchains; pin the toolchain or compare with a tolerance, and print round-trip-safe (`%.17g`, `%.17Lg`, or `%a`).
- Never multiply fixed-point values in their own width; widen first. Always link `-lm` for `math.h`.

## Done when
- Every float comparison in the change uses a tolerance or `nextafter`, and a test covers near-zero, large-magnitude, NaN and inf inputs.
- All external numeric input goes through the `strtof`/`strtod` validation pattern; no NaN or inf crosses a module boundary by accident.
- Any `fesetround` change restores the previous mode and is covered by a runtime test, not a constant-folded one; FP-affecting flags (`-ffast-math`, `-ffp-contract`, `-fno-math-errno`) are explicit in the build files and golden-output tests pass bit-exactly on the pinned toolchain.
- Fixed-point code states its Q format at every interface and uses widened or unsigned intermediates.
