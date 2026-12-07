---
name: cpp-modern-practices
description: Use when writing C++ that must stay within the project's selected standard and supported toolchains. Covers standard selection rationale, feature adoption ladders, deprecated constructs, library versus language features, guidance versioning against toolchains. Not for ownership and lifetime design (see cpp-raii-and-ownership), template and concept mechanics (see cpp-templates-and-concepts), mandated rule sets (see cpp-coding-standards-and-safety).
---

# C++ Modern Practices

## Scope
In: choosing the project's C++ standard, deciding which post-standard features may be adopted and by whom, replacing deprecated constructs, separating language features from library features when toolchains lag, and versioning written guidance against the oldest supported compiler.
Out (see other skills): ownership, smart pointers, lifetime contracts → cpp-raii-and-ownership; writing concepts, constraints, and template code → cpp-templates-and-concepts; enforcing a mandated rule set → cpp-coding-standards-and-safety; recording the baseline standard flag in build files → cpp-project-setup; compiler flag semantics → cpp-compiler-linker-usage; migrating legacy codebases → cpp-legacy-modernization.

## Workflow
1. **Fix the floor**: name the oldest toolchain that must build the project (CI image, embedded vendor SDK, enterprise MSVC). The usable standard is the newest one that floor fully supports — not the newest that exists.
2. **Pick the standard** from the selection table and write it into the build once → cpp-project-setup. Never mix standards across targets in one project; a header compiled at `-std=c++17` by one target and `c++20` by another is an ODR hazard → cpp-abi-and-binary-compatibility.
3. **Split language from library**: a feature is adoptable only when both halves exist. `std::format` needs a library implementation (GCC 13+, Clang 14+ with libc++ 16+), while `consteval` is purely language (GCC 10+, Clang 10+). Check the lag table before adopting any `std::` name.
4. **Gate partial adoptions**: when the floor supports an older standard but most developers use a newer one, adopt the ladder's tier-2 features only behind a documented macro or CI matrix job, and record which tier each feature belongs to.
5. **Sweep deprecated constructs**: compile with deprecation warnings enabled, fix call sites rather than suppressing. A construct deprecated in the current standard is banned; one deprecated for C++Next is flagged in review but not mass-rewritten.
6. **Version the guidance**: every style or practice document states the standard it assumes and the toolchain floor it was checked against. Undated guidance silently rots within one compiler release.
7. **Verify**: the project builds warning-free at the chosen `-std=` on the floor compiler and the newest compiler in CI, and no adopted feature predates the floor.

## Standard selection
| Situation | Standard | Rationale |
|---|---|---|
| New project, current toolchains | C++20 | concepts, ranges, `constexpr` allocation; universally shipped since ~2023 |
| New project, GCC 14+/Clang 17+/MSVC 19.38+ | C++23 | `std::expected`, `std::print`, deducing this; only when every CI image qualifies |
| Vendor SDK or LTS distro (GCC 9 era) | C++17 | floor that still gives structured bindings and `std::optional`; do not fake newer features with macros |
| Mixed fleet, newest common denominator unclear | C++17 | safest default; revisit when the oldest CI image is retired |

## Feature adoption ladder
Adopt in tier order; a tier-3 feature never enters the codebase while any tier-2 gap remains.

| Tier | Features | Floor check |
|---|---|---|
| 1 (C++17 core) | `auto`, structured bindings, `std::optional`, `std::variant`, `if constexpr`, inline variables | GCC 7+, Clang 5+, MSVC 19.14+ |
| 2 (C++20 core) | concepts, ranges, `span`, `std::variant` extensions, three-way comparison, designated initializers | GCC 10+, Clang 10+, MSVC 19.29+ |
| 3 (C++20/23 selective) | `std::format`/`std::print`, `std::expected`, `consteval`, `std::generator`, modules | library lag dominates → check the next table |

## Language versus library lag
| Feature | Kind | Earliest usable |
|---|---|---|
| `consteval`, `constinit` | language only | GCC 10, Clang 10, MSVC 19.29 |
| `std::span`, `std::bit_cast` | library | libstdc++ 10, libc++ 11, MSVC 19.24 |
| `std::format` | library | libstdc++ 13, libc++ 16, MSVC 19.29 |
| `std::expected` | library | libstdc++ 14, libc++ 17, MSVC 19.35 |
| modules | language + library, still divergent | treat as opt-in per target, never project-wide |

## Deprecated and superseded constructs
| Construct | Status | Replacement |
|---|---|---|
| `std::auto_ptr`, `std::random_shuffle`, `std::binary_function` | removed | fix any occurrence immediately → cpp-raii-and-ownership for the pointer replacement |
| `std::iterator`, `std::result_of` | deprecated/removed | derive nothing / `std::invoke_result_t` |
| `volatile`-based atomics, `std::atomic_*` free functions | deprecated in C++20 | `std::atomic<T>` → cpp-concurrency-and-coroutines |
| `std::random_shuffle` successors with implicit seeds | unsafe | `std::shuffle` with an explicit engine |
| `register`, trigraphs, `operator++(int)`-style oddities | removed or warned | rewrite on sight |

## Rules
- Never adopt a feature that the floor toolchain lacks, even if local compilers accept it; the CI floor job is the arbiter.
- Never mix `-std=` values across targets that share headers; one standard per project, recorded once.
- Never use a library feature because its language syntax compiles; check library availability per standard library implementation.
- Prefer deleting deprecated call sites in the same change that discovers them; never let a deprecated construct enter new code.
- Prefer small, reviewable modernization diffs (one construct class per change) over project-wide rewrites → cpp-legacy-modernization for large migrations.
- Never adopt modules, coroutines, or ranges-v3 as a side effect of another change; each is a project-level decision recorded in the guidance document.

## Done when
- The chosen standard and the floor toolchain (name and version) appear in the README and the build file, and they agree.
- Every CI image builds warning-free at that standard on both the floor and newest compiler.
- No adopted feature postdates the floor: spot-check by compiling the tree with the floor compiler's `-std=` flag.
- Deprecation warnings are enabled and the build is clean; any remaining suppression carries a written reason.
- Practice guidance states the standard and toolchain floor it was validated against.
