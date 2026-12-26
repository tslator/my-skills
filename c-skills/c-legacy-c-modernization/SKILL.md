---
name: c-legacy-c-modernization
description: Use when changing old C code safely. Covers seam identification, incremental extraction, K&R and pre-standard constructs, globals inventory, risky idioms, safe deletion of dead code, standards uplift planning. Not for C++ interop boundaries (see c-language-interop), style-only cleanup (see c-formatting-and-linting), rule compliance programs (see c-coding-standards), characterization test design (see c-legacy-test-modernization).
---

# Legacy C Modernization

Framing rule: **make the change safe before you make it modern.** Every step keeps the tree buildable and behaviour identical, verified by tests you did not write at the same time as the change. A step you cannot verify is a rewrite, not a modernisation.

## Scope
In: moving old C onto a modern toolchain incrementally — characterising live behaviour, mechanical standard uplift, the legacy-defect sweep, strangler extraction, standards-uplift planning. C only; C++-specific guidance is out of scope for this area.
Out (see other skills): the UB rules themselves → c-undefined-behavior-and-portability, mandated rule sets and waivers → c-coding-standards, analyzer configuration → c-static-analysis, security rewrites → c-secure-coding, C++ interop boundaries → c-language-interop.

## Workflow
1. **Step 0 — build on a modern toolchain first.** Pin the oldest standard the code actually targets (`-std=c99 -Wpedantic` for most 1990s code), not the newest; record the `-Wall -Wextra -Wpedantic` baseline and apply `-Werror` to new and touched code only.
2. **Triage the toolchain drift** (table below): modern gcc defaults to a recent `-std=`, so old constructs that used to compile now error — fix the constructs.
3. **Characterise before rewriting** (tooling below): uncovered legacy code is not refactored, it is wrapped with tests first (test design: see c-legacy-test-modernization; tooling: c-unit-testing, c-code-coverage).
4. **Migrate mechanically**, one commit per tool: coccinelle, then safe clang-tidy checks, then clang-format alone as a blame-ignorable reformat commit.
5. **Run the legacy-defect sweep** (table below): one commit per defect class, each carrying the flag or grep that proves the class is empty.
6. **Respect the compatibility constraints** (table below) before touching any interface.
7. **Strangle one module at a time** (section below) until the monolith is gone.
8. **Verify**: the tree builds at the pinned standard with the unchanged baseline and the pre-existing tests pass untouched.

## Toolchain drift triage
| Construct | Symptom on a modern compiler | Fix |
|---|---|---|
| K&R definitions (`int f(a) int a; {...}`) | error or `-Wold-style-definition` | convert to prototyped definitions |
| implicit int (`f(x) { ... }`) | error since C99 | add explicit return and parameter types |
| pre-ANSI no-prototype declarations | `-Wstrict-prototypes` | write real prototypes |
| `register` keyword | ignored since C11, `-Wpedantic` noise | delete the keyword only |
| gcc default `-std=gnu17` or newer | code that built in 2003 suddenly fails | pin `-std=` explicitly in the build |

## Characterisation tooling
```bash
cflow -a src/*.c > callgraph.txt                        # call graph and reachability
clang-query -c 'match functionDecl(matchesName("legacy_parse"))' compile_commands.json
spatch --sp-file list_calls.cocci --dir src --include-headers  # every call site of a function
lcov --capture --directory build --output-file cov.info && genhtml cov.info -o cov/
```
A function with zero line coverage is frozen until tests exist for it.

## Mechanical migration commands
```smpl
// sizeof.cocci — allocation sizes: sizeof(T *) becomes sizeof(*p)
@@
type T; identifier p; expression E;
@@
- T *p = kmalloc(sizeof(T), E);
+ T *p = kmalloc(sizeof(*p), E);
```
```bash
spatch --sp-file sizeof.cocci --dir src --in-place --sp-mode=light
# clang-tidy: the checks that are safe to run unattended on legacy code
clang-tidy --checks='-*,modernize-use-nullptr,modernize-use-bool-literals,modernize-use-using,readability-*' -- src/*.c
# clang-format: isolated reformat commit, never mixed with semantic edits
clang-format -i src/*.c && git commit -am "style: reformat all sources"
echo "$(git rev-parse HEAD)" >> .git-blame-ignore-revs   # see c-formatting-and-linting
```
Review every coccinelle and clang-tidy diff by hand; `--in-place` is a suggestion generator, not a merge.

## Legacy-defect sweep
| Defect | Exact finder |
|---|---|
| implicit int, missing prototypes | `-Wmissing-prototypes -Wold-style-definition -Wstrict-prototypes` |
| `strcpy`/`strcat`/`sprintf`/`gets` | `grep -rnE '\b(strcpy\|strcat\|sprintf\|vsprintf\|gets)\s*\(' src/` → bounded forms, see c-secure-coding |
| signed/unsigned comparisons | `-Wsign-compare` |
| `malloc(sizeof T *)` typo | `grep -rnE '(malloc\|calloc\|realloc)\s*\([^)]*sizeof[^)]*\*' src/` |
| unchecked allocators | `grep -rnE '(malloc\|calloc\|realloc)\s*\(' src/`, then check every return value |
| `extern` function declarations in headers | `grep -rn '^extern .*\(.*\);' include/` — functions need no keyword, variables do |
| globals used for state | `nm --defined-only build/*.o \| awk '$2 ~ /[BD]/'` → inventory, then contain |
| `assert` for runtime validation | `grep -rn 'assert(' src/` — asserts vanish under `NDEBUG`; input checks must stay |

## Compatibility constraints
| Constraint | Rule |
|---|---|
| frozen ABI | an exported symbol's signature cannot change: add `foo_v2` and keep the old one, or use a version script → c-release-and-versioning |
| callers you cannot rebuild | a public header change is an ABI event: append-only, no struct reorder, no enum insert |
| build system nobody understands | freeze it; add a thin CMake or Makefile wrapper that shells out rather than rewriting blind → c-cmake, c-make-builds |
| platforms you can no longer test on | keep the cross build compiling in CI (see c-cross-compilation, c-ci-cd) or delete the port |

## Strangler migration
- Add tests at the seam before touching the module (link-time seams: see c-mocking-and-test-doubles).
- Extract one module at a time behind its existing interface; it stays frozen until the last caller moves.
- Delete dead code, never comment it out — git is the archive.
- Written definition of done per module: warning-free at the target standard, covered, sanitizer-clean (see c-sanitizers-and-runtime-checks).

## The modernisation that is not free
- Switching `-std=` changes which constructs are UB and how strictly strict aliasing is enforced; code that "worked" at c89 can break at c17 (rules → c-undefined-behavior-and-portability).
- `-O2` on code with UB breaks differently than `-O0`: optimisers exploit the UB the code relied on, so fix UB before raising `-O`.
- `-fno-strict-aliasing` is a temporary crutch: it must carry a written owner and expiry date in the build file, or it is permanent.

## Rules
- Never change behaviour and modernise syntax in the same commit.
- Never refactor code with zero coverage; wrap it in tests first.
- Never apply `-Werror` to the whole legacy tree at once; new and touched code only.
- Never change an exported symbol's signature; add `foo_v2` or a version script instead.
- Never rewrite a build system you do not understand; wrap it and shell out.
- Never keep a port that no CI job compiles.
- Never add a crutch flag without a written expiry date.
- Never mix a reformat with semantic edits; record it in `.git-blame-ignore-revs`.

## Done when
- The tree builds at the pinned standard with the recorded warning baseline unchanged or smaller.
- Every touched module has tests that predate the change and pass untouched.
- Each mechanical migration (coccinelle, clang-tidy, clang-format) is a separate reviewed commit.
- Every defect class in the sweep table is fixed or has a recorded triage decision.
- Each extracted module meets its written definition of done: warning-free, covered, sanitizer-clean.
