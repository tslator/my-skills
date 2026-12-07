---
name: cpp-formatting-and-static-analysis
description: Use when configuring formatting and static analysis gates for C++ code. Covers clang-format style policy and .clang-format, clang-tidy check selection and baselining, compiler warning coverage, include-cleaner and linters, suppression with justification, CI integration. Not for mandated coding standards programs (see cpp-coding-standards-and-safety), sanitizer workflows (see cpp-sanitizers-and-dynamic-analysis), pipeline layout (see cpp-ci-cd).
---

# C++ Formatting and Static Analysis

## Scope
In: clang-format style selection and `.clang-format` policy, clang-tidy check-group selection and legacy baselining, the compiler warning gate, include-what-you-use configuration, suppression discipline with written justifications, and the exact local commands CI must reproduce.
Out (see other skills): mandated guideline programs, deviations, safety evidence → cpp-coding-standards-and-safety; runtime undefined-behavior detection → cpp-sanitizers-and-dynamic-analysis; pipeline job layout and caching → cpp-ci-cd; coverage thresholds → cpp-code-coverage; fuzz harnesses → cpp-fuzz-and-property-testing; generating `compile_commands.json` → cpp-cmake, cpp-meson-ninja, or cpp-make-and-legacy-builds.

## Workflow
1. **Require a compilation database first**: clang-tidy and include-what-you-use read flags from `compile_commands.json`. If absent, generate it from the build system before configuring anything; never hand-write tidy flags that duplicate compiler defines or include paths.
2. **Pick the format style** from the style table. Default to a built-in preset; write custom keys only where the team has a recorded reason. One `.clang-format` at the repository root; add a nested file only for a subtree with different provenance (generated code, vendored import).
3. **Format the tree once** in a dedicated reformat-only commit; afterwards run `git clang-format` on touched files only. Exclude vendored and generated paths with `ExcludeRegExps`; behavior-preserving modernization commits → cpp-legacy-modernization.
4. **Select clang-tidy checks** from the group table. Start with bugprone plus performance plus a curated readability list; add modernize checks only under an adoption policy → cpp-modern-practices; add cppcoreguidelines checks only once cpp-coding-standards-and-safety has mapped them to the adopted rule set.
5. **Baseline legacy code**: run tidy once, record existing findings in a checked-in baseline, and make CI fail only on *new* findings. Give each baseline group a shrink target; never add new findings to it.
6. **Wire include-cleaner**: run include-what-you-use with a project `--mapping-file` for conventions (e.g., umbrella headers, pimpl includes); apply its edits manually and keep the forward-declaration policy in the mapping file, not in review comments.
7. **Set the compiler warning gate**: `-Wall -Wextra -Wpedantic -Werror` plus `-Wshadow -Wold-style-cast -Wuseless-cast -Wdouble-promotion -Wformat=2`. On multi-compiler projects, suppress a flag per compiler with a comment, never globally.
8. **Apply suppression discipline** per the suppression table: every suppression names one check on one line with a justification; never disable a group project-wide to silence one false positive.
9. **Expose local commands**: document the exact format-check, tidy, and warning-build invocations in the README so CI adds nothing that a fresh clone cannot run → cpp-ci-cd wires them into jobs.
10. **Verify**: on a clean tree the format check exits 0, tidy reports zero findings outside the baseline, and the build is warning-free under `-Werror`.

## Style selection
| Situation | clang-format policy |
|---|---|
| New project, no house style | `BasedOnStyle: Google` or `LLVM`; pick the preset matching the ecosystem the code will live in |
| Joining an existing project | that project's `.clang-format`, verbatim; never reformat to local taste |
| Tabs required (kernel-adjacent) | `UseTab: ForContinuationAndIndentation`, derived from LLVM |
| Custom style | derive from a preset, override ≤ 10 keys, each with a comment stating why |

```yaml
# .clang-format — derived from Google; every override justified inline.
BasedOnStyle: Google
ColumnLimit: 100
DerivePointerAlignment: false   # keep `int* p` stable across refactors
PointerAlignment: Left
IncludeBlocks: Regroup
IncludeCategories:              # own headers, then third-party, then std
  - Regex: '^"(project)/'
    Priority: 1
  - Regex: '^<'
    Priority: 2
ExcludeRegExps:
  - third_party/.*
  - .*/gen/.*
```

## clang-tidy check groups
| Group | Enable when | Notes |
|---|---|---|
| bugprone-* | always | real defects, low false-positive rate |
| performance-* | always | copies, moves, unnecessary by-value params |
| readability-* | after the baseline is clean | enable as a curated list, never the whole group at once |
| modernize-* | only under an adoption policy → cpp-modern-practices | exceptions like modernize-use-nullptr may ship day one |
| cppcoreguidelines-* | when a rule set maps them → cpp-coding-standards-and-safety |
| concurrency-*, clang-analyzer-* | threaded code → cpp-concurrency-and-coroutines; deep path bugs |
| cert-*, portability-* | regulated builds; multi-vendor toolchains |
| abseil-*, boost-*, etc. | only when that dependency exists → cpp-dependency-management |

```yaml
# .clang-tidy — pin the same LLVM release as clang-format; versions drift together.
Checks: >
  bugprone-*,-bugprone-easily-swappable-parameters,performance-*,
  readability-identifier-naming,readability-braces-around-statements,
  modernize-use-nullptr,modernize-use-override,clang-analyzer-core.*
WarningsAsErrors: 'bugprone-*,performance-*'
HeaderFilterRegex: '^(src|include)/.*'
CheckOptions:
  - key: readability-identifier-naming.NamespaceCase
    value: lower_case
```

## Suppression discipline
| Mechanism | Allowed | Never |
|---|---|---|
| `NOLINTNEXTLINE(check)` | one line, names the check, followed by `// reason: ...` | bare `NOLINT`; file-top blanket forms |
| `Checks: -x` in .clang-tidy | a check wrong for the whole project, with an inline comment | silencing a pile of findings |
| checked-in baseline file | frozen legacy debt with a per-group shrink target | adding new findings to it |
| `-w` / dropping `-Werror` | never | — |

## Rules
- Never mix a reformat with logic changes in one commit; the formatter commit must be reviewable by diff size alone.
- Never run clang-tidy without `compile_commands.json`; guessed flags produce false positives that poison the gate.
- Never leave a bare `NOLINT` or a group-level disable without a written justification in the same line or file.
- Never enable a check group you have not triaged once end-to-end; untriaged noise gets the group deleted in frustration.
- Prefer pinning clang-format, clang-tidy, and include-what-you-use to one LLVM release, recorded in the README; mixed versions reshuffle diagnostics between machines.
- Never let CI use flags or configs not documented locally; the README commands and the gate commands must be byte-identical.

## Done when
- `.clang-format` exists at the repository root and `clang-format --dry-run -Werror` over tracked non-excluded sources exits 0.
- `.clang-tidy` exists and `clang-tidy -p build` reports zero findings outside the checked-in baseline; the baseline is empty or each group names a shrink target.
- Every `NOLINT` in the tree names at least one check and carries a justification comment (a grep for bare `NOLINT` returns nothing).
- The default build compiles warning-free with `-Werror` on every supported compiler.
- The README lists the exact format-check, tidy, include-cleaner, and build commands, and they match what CI runs.
