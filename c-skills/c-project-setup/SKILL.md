---
name: c-project-setup
description: Use when establishing or restructuring a C project's layout and baseline configuration. Covers directory layout, source and header separation, chosen C standard, compiler default, warning and warning-error baseline, documented build commands. Not for a complete bootstrap (see c-new-project), picking the build system (see c-build-system-selection), third-party discovery (see c-dependency-management), pipelines (see c-ci-cd).
---

# C Project Setup

## Scope
In: directory layout for hosted C projects, which headers are public, the recorded C standard and compiler default, the warning and `-Werror` baseline, out-of-tree build directories, `.gitignore`, and the build commands the README promises.
Out (see other skills): full bootstrap that also wires tests, CI, and docs → c-new-project; Make versus CMake versus Meson → c-build-system-selection; finding or vendoring third-party code → c-dependency-management; pipeline definitions → c-ci-cd; header and linkage structure inside a module → c-code-organization; full flag semantics → c-compiler-linker-usage; bare-metal or RTOS layout → c-embedded-project-setup.

## Workflow
1. **Classify the project** as hosted library, command-line tool, or firmware. That single choice decides whether a public header directory exists and whether headers get installed. Firmware layout, startup code, and linker scripts are not this skill → c-embedded-project-setup.
2. **Create the layout** from the table below. One module equals one public header plus one or more sources; a module's private headers stay beside its sources, never in the public directory.
3. **Record the C standard** using the standard table and write the exact `-std=` flag into the build file. Never rely on a compiler's built-in default mode.
4. **Fix the compiler default**: name one compiler and version in the README, and make `cc` resolve to it. Keep both gcc and clang building whenever either is plausible — free at setup, pays off for analyzers later. A non-host target → c-cross-compilation.
5. **Set the warning baseline**: `-Wall -Wextra -Wpedantic -Werror` plus the relax list. Apply it project-wide first, then relax individual warnings only where the table gives a reason.
6. **Force out-of-tree builds**: one build directory per configuration, all gitignored, no artifacts under `src/`. Make the build emit `compile_commands.json` into that directory so later analyzers need no new flags.
7. **Document the commands**: exactly one configure line, one build line, one test line in the README, each copy-pasteable from a fresh clone. Build-system syntax comes from c-build-system-selection; record only the chosen commands.
8. **Defer the heavy checks**: sanitizers, coverage, static analyzers, and formatters are later steps. Record them as next steps with their owning skills; do not add their flags to the baseline build.
9. **Verify**: fresh clone plus the documented commands builds with zero warnings under `-Werror`, the test command runs, and `git status` stays clean afterwards.

## Layout by project kind
| Kind | Public headers | Rule |
|---|---|---|
| Hosted library | `include/<proj>/` | one header per module, installed for consumers → c-libraries-and-packaging |
| Command-line tool | none by default | headers live in `src/`; add a public directory only once something else links against it |
| Firmware | driver headers only | different memory and startup assumptions → c-embedded-project-setup |

Default tree for a hosted project:
```
proj/
├── include/proj/    public headers, one per module
├── src/             sources plus private headers, module subdirectories
├── tests/           one test file per module, names mirror src
├── docs/
├── build/           gitignored, one directory per configuration
├── README.md
└── .gitignore
```

## Standard and compiler defaults
| Situation | Standard flag | Why |
|---|---|---|
| New hosted project, current toolchain | `-std=c17` | default choice, the mature published revision |
| Toolchain older than GCC 8 or Clang 6 | `-std=c11` | floor that still gives `_Static_assert` and `threads.h` |
| Greenfield on GCC 15 or Clang 19 and newer | `-std=c23` | only when every contributor and CI image has it |
| POSIX or GNU extensions required | `-std=gnu17` | needed for `open`, `asprintf`, `poll`; state it in the README instead of dropping `-Wpedantic` |

| Host | Compiler default |
|---|---|
| Linux | `gcc` primary, `clang` secondary for analyzers |
| macOS | `clang` (Apple clang) |
| Windows | MSVC `cl`, with warning parity → c-windows-msvc-portability |
| Cross target | recorded triplet plus toolchain file → c-cross-compilation |

## Warning baseline
| Flag set | Policy |
|---|---|
| `-Wall -Wextra -Wpedantic` | always on, in every configuration |
| `-Werror` | always on in the default configuration; silence one warning with a comment, never drop the gate |
| `-Wshadow -Wcast-qual -Wconversion -Wsign-conversion` | add per module once the baseline is clean; `-Wconversion` is noisy on numeric code |
| `-Wunused-parameter` | keep on; silence callbacks with `(void)param;`, use `-Wno-unused-parameter` only for generated code |
| `-Wsystem-headers` | never; vendored and system headers flood the output |
| MSVC parity | `/W4 /permissive- /WX`, mapped flag by flag → c-windows-msvc-portability |

## Build commands and build directories
Record only the block that matches the chosen build system; keep the flags identical across systems so a warning is a warning everywhere.
```sh
# CMake
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_STANDARD=17 \
  -DCMAKE_C_FLAGS="-Wall -Wextra -Wpedantic -Werror"
cmake --build build -j"$(nproc)"

# Meson plus Ninja
meson setup build --buildtype=debug
meson compile -C build && meson test -C build
```
```gitignore
build*/
*.o
*.a
*.so
*.d
compile_commands.json
```
Use `build-asan/`, `build-rel/`, `build-cov/` for extra configurations instead of reusing one directory; switching configuration in place rebuilds everything and hides stale objects.

## Deferred checks
| Deferred concern | Owner | Add it once |
|---|---|---|
| ASan, UBSan, TSan build matrices | c-sanitizers-and-runtime-checks | a test suite exists → c-unit-testing |
| gcov and lcov thresholds | c-code-coverage | coverage is reported at least once |
| clang-tidy, cppcheck, gcc analyzer | c-static-analysis | the baseline compiles warning-free |
| clang-format and lint gates | c-formatting-and-linting | before the first outside contributor |
| Compiler and standard matrix jobs | c-ci-cd | the repository is pushed |

## Rules
- Never compile into the source tree; prefer one gitignored build directory per configuration.
- Never ship a baseline build without `-Werror`; relax a single warning with a written reason instead of turning the gate off.
- Never let the C standard be implicit; the `-std=` flag appears in both the build file and the README.
- Never place a private header in the public header directory; only headers consumers may include live there.
- Never choose the build system here; that decision belongs to c-build-system-selection and must be made before step 7.
- Never add third-party code during setup; hand discovery and pinning to c-dependency-management.
- Never add sanitizer, coverage, or analyzer flags to the default configuration; they are separate configurations.
- Prefer recording tool versions (compiler, build tool, CMake or Meson) in the README so a fresh session reproduces the same build.

## Done when
- `git ls-files` lists the public header directory (or documents its deliberate absence for a tool), `src/`, `tests/`, and `README.md`, and no object or binary files are tracked.
- A fresh clone built with only the README commands exits 0 with zero warnings while `-Werror` is present.
- The README names the standard flag, the compiler and version, and exactly one configure, build, and test command.
- Every public module has exactly one header in the public directory and no private header is installed or included across module boundaries.
- `git status` is clean after a full build, proving every artifact path is ignored.
- Deferred concerns are listed as next steps with their owning skills and none of their flags are in the default build.
