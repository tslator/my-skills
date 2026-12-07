---
name: cpp-legacy-modernization
description: Use when refactoring legacy C++ incrementally while preserving behavior. Covers characterization tests and seams, deprecated and unsafe construct replacement, C-to-C++ idiom migration, macro and inheritance cleanup, standards uplift planning, safe deletion of dead code. Not for ABI-constrained public interfaces (see cpp-abi-and-binary-compatibility), style-only reformatting (see cpp-formatting-and-static-analysis), modern-feature adoption policy (see cpp-modern-practices).
---

# Legacy Modernization

## Scope
In: behavior-preserving refactoring of existing C++ — characterization tests and seams, the C-to-C++ idiom ladder, macro and inheritance cleanup, standards uplift sequencing, and safe deletion of dead code.
Out (see other skills): ABI-constrained public interfaces → cpp-abi-and-binary-compatibility; style-only reformatting → cpp-formatting-and-static-analysis; which modern features the project may adopt → cpp-modern-practices; test-double implementation → cpp-mocking-and-test-doubles; unit test design → cpp-unit-testing; migrating the build itself → cpp-make-and-legacy-builds; memory-error interpretation → cpp-sanitizers-and-dynamic-analysis.

## Workflow
1. **Triage before touching code**: rank modules by churn (per-path `git log` counts) × risk (grep for `malloc`, raw `new`/`delete`, manual cleanup, deep hierarchies, function-like macros). Modernize only hot or unsafe modules; stable cold code is not worth churn.
2. **Pin behavior first**: write characterization tests asserting what the code *does*, not what it *should* do, before the first edit. If a module has no reachable entry point for a test, add a seam from the table below first.
3. **One transformation class per commit**: one commit converts `char*` + length pairs to `std::string_view`, a separate commit converts loops to algorithms. A commit mixing structure and behavior changes cannot be bisected when it breaks.
4. **Climb the idiom ladder in risk order** (table below): apply the low-risk rungs project-wide, medium and high rungs only in modules with characterization coverage.
5. **Clean macros by category**: function-like macros → `constexpr` or inline functions; configuration macros → build options via cpp-configuration-management; header guards and token-pasting helpers are deferred, not forced.
6. **Flatten inheritance only with evidence**: an override that is never overridden becomes a free function or a `std::function` member; keep a virtual interface when a seam or genuine extension point needs it. Hierarchy design rules → cpp-object-oriented-design.
7. **Uplift the standard in sequence** (uplift table): bump the project standard first, fix deprecation warnings, adopt new features later under cpp-modern-practices.
8. **Delete dead code only after proving it dead** (checklist below), in a dedicated commit containing nothing else, so `git revert` restores exactly the deleted code.
9. **Verify**: characterization tests pass at every commit, the uplifted build is warning-free, and outputs on the pinned inputs are byte-identical to the pre-refactor binary.

## Characterization tests and seams
| Legacy shape | Seam to introduce | How |
|---|---|---|
| Class with virtual methods | existing interface | inject a fake through the constructor |
| Free functions calling globals | link seam | test binary links a fake implementation of one translation unit |
| Function reading clock or RNG | parameter seam | add a defaulted clock/RNG parameter, default keeps production behavior |
| C-style module of file-scope statics | extracted object | move the statics into a struct behind a small interface |
| Inline header spaghetti | compile seam | compile the TU twice, once with the dependency swapped by macro |
Decision rule: prefer parameter seams over link seams (visible and refactor-safe); use link seams only when the call graph cannot change.

## C-to-C++ idiom migration ladder
| C idiom | C++ replacement | Risk gate |
|---|---|---|
| `malloc`/`free` buffers | `std::vector`/`std::string` first, `std::unique_ptr` after | low — replace containers before smart pointers |
| `char*` + length pairs | `std::string_view` at boundaries, `std::string` for ownership | low — find hidden NUL-termination assumptions |
| `#define` constants | `constexpr` names in a namespace | low |
| `qsort(fnptr)` | `std::sort` with a lambda | low — verify the comparator is a strict weak ordering |
| `printf`-family formatting | `std::format` or streams | low |
| index loops over known ranges | range-for and algorithms | low |
| `typedef struct` + `init()` functions | class with constructors enforcing invariants | medium — every init call site must be found |
| `goto fail` cleanup chains | RAII destructors | medium — cleanup order must be exactly reversed |
| inheritance used only for code sharing | composition plus free functions | high — only with tests pinning dispatch behavior |

## Standards uplift and dead-code deletion
| Current standard | Next step | Fix before declaring the uplift done |
|---|---|---|
| C++98/03 | C++11/14 | dynamic exception specifications, `auto_ptr`, implicit-copy surprises on owning types |
| C++11/14 | C++17 | `register`, `std::random_shuffle`, throw-expression removals |
| C++17 | C++20 | two-phase-lookup errors GCC reports, macro collisions with `and`/`or`/`bitand` |
Uplift rule: the whole project moves together — mixed standards across targets are an ODR hazard — and one uplift lands in one release cycle.
```text
Dead-code deletion checklist (all four must hold):
1. grep the repo for the symbol, including tests, build files, and generated code.
2. Linker proof: symbol absent from the map file, or gc-sections drops it; exported
   symbols need cpp-abi-and-binary-compatibility before removal.
3. Coverage proof: lines uncovered across the full suite and the whole CI matrix.
4. Delete in its own commit; build and tests pass without it; watch one release.
```

## Rules
- Never change behavior and structure in the same commit; a reviewer must be able to name which lines can change semantics.
- Never edit a module without characterization coverage first; untested modernization is a rewrite.
- Never delete code whose only evidence of liveness is a missing grep — require the linker and coverage proofs too.
- Never comment out dead code; delete it, git history is the archive.
- Never uplift the C++ standard for one target or directory only; the project moves as a whole.
- Never touch an ABI-stable exported interface from this skill → cpp-abi-and-binary-compatibility owns it.
- Prefer deleting over replacing: dead code carries no migration cost.
- Prefer one transformation class per commit so any regression bisects to a single rung of the ladder.
- Never keep migration scaffolding after the module ships: remove test-only seams added for the migration in a final commit.

## Done when
- Every touched module has characterization tests that passed before the first edit and pass now.
- `git log --oneline` over the modernized range shows one transformation class per commit.
- The build compiles at the target standard with zero deprecation warnings under `-Wdeprecated`.
- Every deleted symbol has a dedicated deletion commit and is absent from the linker map and coverage report.
- No function-like macro remains in a modernized module without a recorded reason.
- Remaining unsafe constructs are listed with their churn × risk ranking as the next batch.
