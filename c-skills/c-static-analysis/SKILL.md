---
name: c-static-analysis
description: Use when running static analyzers over C code. Covers clang-tidy check selection, cppcheck and gcc analyzer configuration, compiler warning coverage, baselining and triage, suppressing false positives with justification, CI integration. Not for formatting rules (see c-formatting-and-linting), mandated coding standards (see c-coding-standards), pipeline layout (see c-ci-cd).
---

# Static Analysis

## Scope
In: analyzer and checker selection, committed configs, compile-database wiring, warning coverage, baselining legacy noise, triage discipline, justified suppressions.
Out (see other skills): formatting and style-only lint → c-formatting-and-linting, mandated rule sets and waivers → c-coding-standards, pipeline job layout → c-ci-cd, UB semantics behind a finding → c-undefined-behavior-and-portability, security-specific rules → c-secure-coding, runtime detection → c-sanitizers-and-runtime-checks, input-dependent crashes → c-fuzz-testing, human defect review → c-code-review, where flags live in the build → c-compiler-linker-usage.

## Workflow
1. **Generate `compile_commands.json` first** (section below). Without it clang-tidy guesses include paths and clangd misindexes; every later step assumes it exists.
2. **Turn on compiler warnings and one interprocedural analyzer per compiler**: `-Wall -Wextra -Wshadow -Wconversion` in every build, plus `gcc -fanalyzer` under GCC and clang's checker set under Clang. Warnings are the cheapest class and belong in every build, not only CI.
3. **Commit `.clang-tidy` and a cppcheck suppression file** so local and CI runs agree; per-CI-flag drift is the usual cause of "passes locally, fails in CI".
4. **Start from the starter check set below, then enable one finding class at a time.** Fix every instance of a class or suppress it with a reason before enabling the next.
5. **Baseline legacy noise**: run the full set once, then either commit the suppressions that cover the existing hits or restrict the gate to changed lines with the diff command below. Never leave a gate that has been `continue-on-error` since it was added.
6. **Triage every finding as fix-or-suppress-with-reason** (Rules); a bare `NOLINT()` is itself a finding.
7. **Route to the right tool** with the "static or dynamic" table before promising a class is covered.
8. **Verify**: the gate fails on the planted bug below, passes on clean code, and a fresh clone reproduces both from committed config alone.

## compile_commands.json
Every Clang tool reads this one file; generate it in the build directory and symlink it to the repo root for clangd.
```bash
cmake -S . -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON   # CMake ≥3.20: --compile-commands
meson setup build                                        # Meson writes it by default
bear -- make                                             # plain Makefiles: wrap the build
```
Run analyzers with `-p build` (clang-tidy) or `-b build` (clang-analyzer). A stale database after a header move produces phantom "file not found" findings — regenerate before triaging.

## Analyzer set
| Tool | Uniquely good at | Invocation |
|---|---|---|
| Compiler warnings | every build, zero extra cost; `-Wall -Wextra -Wshadow -Wconversion -Wformat=2 -Wvla` | compile flags |
| GCC analyzer | interprocedural leaks, double frees, use-after-free in GCC builds | `gcc -fanalyzer -Wanalyzer-too-deep-polynomial` |
| Clang static analyzer | deep path-sensitive bug models; checker packages below | `clang --analyze -Xclang -analyzer-checker=core,unix,deadcode,nullability` |
| clang-tidy | per-check control, `WarningsAsErrors`, IDE + CI from one `.clang-tidy` | `clang-tidy -p build src/*.c` |
| cppcheck | finds real bugs with no build system at all | `cppcheck --enable=warning,style,performance,portability --error-exitcode=1 src/` |
| Cppcheck MISRA addon | rule-set enforcement | → c-coding-standards |

Clang checker packages: `core` (null deref, bad casts), `deadcode` (unreachable code, inert assignments), `unix` (malloc/free, file APIs), `nullability`, `security` (buffer and format string) are the starter set. `debug.*` and `optin.*` are noisy or expensive — enable only while hunting one bug class. `alpha.*` is experimental: never in a gate.

## .clang-tidy
```yaml
Checks: >
  -*,bugprone-*,cert-*,clang-analyzer-core.*,clang-analyzer-unix.*,
  clang-analyzer-deadcode.*,misc-*,performance-*,
  -misc-include-cleaner,-bugprone-easily-swappable-parameters
WarningsAsErrors: 'bugprone-*,clang-analyzer-*'
HeaderFilterRegex: '^(src|include)/'
```
Never enable everything: `*` pulls in `readability-*` and `modernize-*` style churn that buries the defect checks, and teams that drown in that noise turn the whole gate off. Enable a group, drive its findings to zero, keep `WarningsAsErrors` on the defect groups only. Commit the file; CI runs `clang-tidy -p build` with no extra flags so local and CI cannot disagree.

## cppcheck
```bash
cppcheck --enable=warning,style,performance,portability --error-exitcode=1 \
  --inline-suppr --suppressions-list=.cppcheck.supp --project=build/compile_commands.json src/
```
`--enable=warning` alone misses leaks (`style`); `--enable=all` adds `information` noise and `missingInclude` spam — add `--suppress=missingIncludeSystem`. In `.cppcheck.supp`, one line per accepted class with a comment: `external:*` for vendored code, `uninitvar:legacy/parser.c` for a known-bad file. `--inline-suppr` accepts `// cppcheck-suppress memleak` comments at the site.

## Static or dynamic
| Question | Right tool |
|---|---|
| Leak, UAF, overflow on a path tests already reach | static analyzer or c-sanitizers-and-runtime-checks |
| Same, but only reachable from malformed input | c-fuzz-testing beats both |
| Data race | c-sanitizers-and-runtime-checks — static tools cannot prove one |
| UB semantics behind a finding | c-undefined-behavior-and-portability |
| Style or formatting | c-formatting-and-linting |

## Running on changed files only
```bash
git diff --name-only origin/main...HEAD -- '*.c' '*.h' | xargs -r clang-tidy -p build
run-clang-tidy -p build -files-comregexp='(src|include)/.*'   # whole tree, parallel
```
On legacy code, gate only the diff: new findings block the merge while the baseline is burned down class by class.

## Triage and baselining
- One class per change: enabling `bugprone-*` and `performance-*` in one commit makes failures unattributable.
- Every suppression names analyzer, check id, scope, and reason — one line each, reviewable in a diff.
- Escalation rule: if a suppressed class produces three later findings elsewhere, the suppression was wrong — remove it and fix the class.
- A suppression file nobody can explain is a bug list; audit it quarterly and delete expired entries.

## Teaching the analyzer
- `if (!p) return -ENOMEM;` then a later null-check on `p` is a false positive only if the analyzer lost the fact — `assert(p)` after the check restores it and documents the invariant.
- Impossible paths: end them with `__builtin_unreachable()` (GCC/Clang) or `default: abort();` in exhaustive switches; both stop the analyzer and tell UBSan (c-sanitizers-and-runtime-checks) the path must not run.
- `__attribute__((assume(p != NULL)))` (C23) states facts without runtime cost where `assert` is compiled out.
- `unix.Malloc` false positives on custom allocators: annotate wrappers so free-pairs match, or suppress that id at the call site with a reason — never disable the checker project-wide.

## Rules
- Never leave a bare `NOLINT()` or `NOLINTNEXTLINE()`: require `// NOLINT(check-id) — reason` on the same line; a reviewer must see why.
- Never disable a whole analyzer or set `error-exitcode=0` to unblock a release; suppress the specific id instead and file the fix.
- Never trust "zero findings" from a tool that cannot compile the code: confirm clang-tidy parsed each file (no `error: ... file not found` lines) before reporting clean.
- Never run analyzers on generated code — exclude `*.pb-c.c` and build outputs in the config.
- Prefer fixing the model over suppressing: a finding repeated across files usually means a missing annotation or API contract, not N bugs.
- Never let CI pass with an empty compile database or zero analyzed files; count the files and fail on zero.

## Done when
- `compile_commands.json` is generated by the build and `clang-tidy -p build` parses every source file without include errors.
- `.clang-tidy` and the cppcheck suppression file are committed, and CI invokes both with no extra flags.
- The gate fails on a planted `int *p = NULL; *p = 1;` and passes on clean code.
- Every suppression line names a check id and a reason; no bare `NOLINT()` remains (`grep -rn 'NOLINT()' src/` is empty).
- Each enabled check group has zero findings or a dated suppression explaining each one.
