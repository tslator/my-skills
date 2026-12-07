---
name: cpp-scientific-and-numerical-computing
description: Use when integrating numerical libraries and running reproducible computations in C++. Covers Eigen and BLAS and LAPACK integration, precision and accumulation error management, vectorization and compiler flag interaction, unit handling, deterministic builds across platforms. Not for general performance tuning (see cpp-benchmarking), result serialization (see cpp-serialization-and-protocol-handling), build configuration (see cpp-cmake).
---

# Scientific and Numerical Computing

## Scope
In: choosing and linking Eigen, BLAS, and LAPACK; keeping numerical libraries behind a thin internal interface; precision policy and accumulation-error control; compiler floating-point and vectorization flag decisions; physical-unit discipline; making results reproducible across machines and thread counts.
Out (see other skills): profiling and speed work once correctness is settled → cpp-benchmarking; writing results to files or wire formats → cpp-serialization-and-protocol-handling; CMake mechanics → cpp-cmake; public API shape → cpp-api-and-library-design; memory pooling for hot kernels → cpp-memory-and-allocation; corpus/property testing of kernels → cpp-fuzz-and-property-testing; GPU compute stacks → out of scope for this area.

## Workflow
1. **Classify the workload** and pick the tool per the selection table: large dense linear algebra goes to BLAS/LAPACK, small fixed-size geometry stays in Eigen, sparse problems need a sparse library chosen explicitly — never dense-matrix habit on a sparse system.
2. **Choose the BLAS/LAPACK implementation** (table below), pin its version through cpp-dependency-management, and wire it in CMake per the snippet. Configure must fail loudly if the chosen implementation is absent; a silent fallback to reference LAPACK changes both speed and bits.
3. **Confine numerical types to a backend module**: public headers expose plain spans and your own value types, never `Eigen::` or LAPACK symbols; the backend translates at the boundary.
4. **Set the precision policy once**: `double` is the default everywhere; `float` only where a measurement justifies it, and then with a `double` accumulator for any reduction over more than ~10⁴ elements. Record the policy in the module header.
5. **Fix the floating-point flags** per the flags table before optimizing anything: `-ffp-contract=off` for reproducible builds, never `-ffast-math` globally. If a kernel genuinely needs reassociation, isolate it in one translation unit with a pragma and a written tolerance change.
6. **Vectorize by structure first**: contiguous layouts, unit-stride loops, no aliasing (`__restrict` or copies); verify with `-fopt-info-vec` or the disassembly, then consider `-O3 -march=` levels per the table. Tuning beyond this → cpp-benchmarking.
7. **Enforce units at the interface**: strong typedefs or a units library on public function parameters; a raw `double` parameter named `t` is a defect, `t_seconds` or `Duration` is not.
8. **Pin determinism inputs**: BLAS version, thread count (`OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS`), compiler flags, and input data all appear in the reproducibility note; reductions change bits when thread count changes.
9. **Verify**: golden dataset outputs are bit-identical across the CI matrix on identical toolchains, cross-architecture results agree within a documented tolerance, and every kernel has a reference-comparison test with explicit absolute/relative tolerances.

## Library and implementation selection
| Workload | Use | Why / hazard |
|---|---|---|
| Small fixed-size vectors/matrices (≤ ~64, geometry, robotics) | Eigen (header-only) | expression templates, compile-time sizes; do not pay BLAS dispatch here |
| Large dense multiply/factorize (≥ ~1000², level-3 kernels) | BLAS + LAPACK | tuned kernels beat hand loops; Eigen can delegate via `EIGEN_USE_BLAS` |
| Mixed: Eigen app, heavy dense kernels | Eigen + `EIGEN_USE_BLAS` | keeps one API, routes `gemm`/`solve` to BLAS |
| Sparse systems | a named sparse library (documented choice) | dense storage on sparse data is a memory and time cliff |
| BLAS implementation | OpenBLAS default; MKL only if its license and per-arch gains are accepted; reference LAPACK as correctness oracle | pin whichever ships; results differ between them |

```cmake
find_package(Eigen3 3.4 CONFIG REQUIRED)
find_package(BLAS REQUIRED)   # record WHICH implementation in a status message
find_package(LAPACK REQUIRED)
target_link_libraries(sci_backend PRIVATE Eigen3::Eigen ${LAPACK_LIBRARIES} ${BLAS_LIBRARIES})
```
- Interface mismatch is silent corruption: an ILP64 BLAS (64-bit `int` indices) linked into an LP64 build corrupts memory without a diagnostic. One interface per binary; set the matching define (`-DBLA_64BIT`, `MKL_INT`) project-wide and assert `sizeof(blas_int)` in a test.

## Precision and accumulation
| Decision | Rule |
|---|---|
| Storage type | `double` by default; `float` only after measurement, never `long double` in stored or exchanged results (80-bit x87 is not portable) |
| Reductions | accumulate in one width up, pairwise or Kahan summation beyond ~10⁴ terms; naive float sum error grows O(N), pairwise O(log N) |
| Mixed expressions | no implicit narrowing in hot paths; write the cast and the reason |
| Comparison | never `==`; a documented `rel_tol`/`abs_tol` pair per test, sized from the error analysis, not 1e-9 by ritual |

```cpp
// Kahan compensated sum — the floor for any float reduction feeding a decision.
double kahan_sum(std::span<const float> xs) {
    double sum = 0.0, c = 0.0;
    for (float x : xs) {
        double y = double(x) - c;
        double t = sum + y;
        c = (t - sum) - y;
        sum = t;
    }
    return sum;
}
```

## Floating-point and vectorization flags
| Flag | Policy |
|---|---|
| `-O2` | baseline for all targets |
| `-O3 -march=x86-64-v3` (or `-mcpu=` on Arm) | numerical translation units only, and pin the microarchitecture level in CI — `-march=native` makes CI and production disagree bit-for-bit |
| `-ffast-math` | never project-wide: it reassociates reductions, disables NaN/Inf semantics, and breaks IEEE guarantees silently |
| `-ffp-contract=off` | set explicitly for reproducible builds; GCC's default `fast` folds FMA, so an FMA host and a non-FMA host diverge |
| `-fno-math-errno` | safe; permits more libm inlining without changing results |

## Rules
- Never let `Eigen::`, BLAS, or LAPACK types appear in a public header; the backend module owns them.
- Never mix ILP64 and LP64 objects in one link, and never leave the BLAS implementation unpinned and unpinned-by-name in the build log.
- Never enable `-ffast-math` on a target that also compiles non-numerical code; if a kernel needs it, isolate that kernel and document the changed semantics.
- Never ship a reduction over `float` data with a `float` accumulator; accumulate one width up.
- Never rely on `long double`, `M_PI`, or libm results being bit-identical across libstdc++/libc++ or compiler versions — compare with tolerance.
- Prefer thread count and BLAS version pinned in the reproducibility note over "works on my machine" determinism claims.
- Never tune before the reference-comparison test exists; correctness tolerance is declared before performance work → cpp-benchmarking.

## Done when
- Public headers of the numerical module include no Eigen/BLAS/LAPACK headers, and a test asserts the backend boundary compiles without them.
- The CMake configure step names the exact BLAS/LAPACK implementation and version, and fails when it is missing.
- No build configuration contains `-ffast-math` or `-march=native`; `-ffp-contract` is set explicitly.
- Every kernel has a test comparing against a reference (naive loop or reference LAPACK) with documented tolerances, and a reduction test bounds accumulation error for its worst-case input size.
- A golden input produces bit-identical output across the CI matrix at fixed thread count, and the thread-count sensitivity of reductions is documented.
- Public numerical interfaces carry units (strong typedef or suffix naming) with no bare dimensionless `double` parameters.
