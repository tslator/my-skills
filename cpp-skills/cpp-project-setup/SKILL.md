---
name: cpp-project-setup
description: Use when establishing or restructuring a C++ project's layout and baseline configuration. Covers directory layout, source and header separation, chosen C++ standard, compiler default, warning and warning-error baseline, documented build commands. Not for a complete bootstrap (see cpp-new-project), third-party discovery (see cpp-dependency-management), pipelines (see cpp-ci-cd).
---

# C++ Project Setup

## Scope
In: directory layout for hosted C++ projects, public versus private headers, the recorded C++ standard and compiler default, the warning and `-Werror` baseline, out-of-source build directories, and the build commands the README promises.
Out (see other skills): full bootstrap wiring tests, CI, and docs → cpp-new-project; finding or vendoring third-party code → cpp-dependency-management; pipeline definitions → cpp-ci-cd; module boundaries inside the codebase → cpp-code-organization; per-flag semantics → cpp-compiler-linker-usage; team-wide compiler pinning → cpp-toolchain-management; editor and clangd wiring → cpp-development-environment; firmware layout → cpp-embedded-project-setup.

## Workflow
1. **Classify the project** as hosted library, header-only library, command-line tool, or firmware; that choice decides whether a public header directory and install rules exist. Firmware → cpp-embedded-project-setup.
2. **Settle the build system** if undecided: CMake when anything will consume the project via `find_package`, Meson plus Ninja for greenfield code with no CMake consumers, plain Make only inside existing legacy trees → cpp-cmake, cpp-meson-ninja, cpp-make-and-legacy-builds.
3. **Create the layout** from the tables below: one module equals one public header plus one or more sources; private headers stay beside sources under `src/`, never in the public directory.
4. **Record the standard** as an exact `-std=c++NN` or `CMAKE_CXX_STANDARD` with extensions OFF; never rely on a compiler's built-in default mode.
5. **Fix the compiler default**: name one compiler and version in the README and keep gcc and clang both building wherever either is plausible. Non-host target → cpp-cross-compilation.
6. **Set the warning baseline** project-wide, then relax single warnings only where the table gives a written reason.
7. **Force out-of-source builds**: one gitignored directory per configuration, and emit `compile_commands.json` at configure time so clangd and analyzers need no new flags.
8. **Document exactly one configure, build, and test command** in the README, each copy-pasteable from a fresh clone.
9. **Verify**: fresh clone plus README commands builds warning-free under `-Werror`, the test command runs, and `git status` stays clean afterwards.

## Layout and standard
| Kind | Public headers | Rule |
|---|---|---|
| Hosted library | `include/<proj>/` | one header per module, exported → cpp-libraries-and-packaging |
| Header-only library | `include/<proj>/` only | INTERFACE target, no `src/` |
| Command-line tool | none by default | headers live in `src/` until something else includes them |
| Firmware | driver headers only | different memory and startup assumptions → cpp-embedded-project-setup |

Default tree: `include/proj/`, `src/` (module subdirectories), `tests/` (names mirror `src/`), `docs/`, `build/` (gitignored), `README.md`, `.gitignore`.

| Situation | Standard | Floor that really supports it |
|---|---|---|
| New hosted project (default) | `-std=c++20` | GCC 11, Clang 15, MSVC 17.3 — GCC 10 and Clang 14 lack usable ranges |
| LTS distros, conservative baseline | `-std=c++17` | GCC 9, Clang 9, VS2019 16.4 — the floor for `std::filesystem` |
| Every contributor and CI image is current | `-std=c++23` | GCC 13, Clang 17, MSVC 17.11 |

Host defaults: Linux `g++` primary with `clang++` secondary for analyzers; macOS Apple clang (upstream clang when C++20 features are needed); Windows MSVC with `/std:c++20`; cross targets carry a recorded triplet → cpp-cross-compilation.

## Warning baseline and build commands
| Flag set | Policy |
|---|---|
| `-Wall -Wextra -Wpedantic -Werror` | always on, in every configuration |
| `-Wshadow -Wold-style-cast -Wnon-virtual-dtor -Wcast-qual` | on from the start; C++-specific and quiet on clean code |
| `-Wconversion -Wsign-conversion` | add per module once the baseline is clean; noisy around numeric casts |
| MSVC parity | `/W4 /permissive- /WX` plus `/w44265`; map flag by flag, never assume parity |

```sh
# CMake
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_STANDARD=20 \
  -DCMAKE_CXX_EXTENSIONS=OFF -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DCMAKE_CXX_FLAGS="-Wall -Wextra -Wpedantic -Werror"
cmake --build build -j"$(nproc)"
# Meson plus Ninja
meson setup build --buildtype=debug && meson compile -C build && meson test -C build
```
Ignore `build*/`, `compile_commands.json`, objects, and binaries. Use `build-asan/`, `build-rel/`, `build-cov/` for extra configurations; reconfiguring one directory in place rebuilds everything and hides stale objects.

## Deferred checks
| Concern | Owner | Add it once |
|---|---|---|
| ASan, UBSan, TSan matrices | cpp-sanitizers-and-dynamic-analysis | a test suite exists → cpp-unit-testing |
| gcov and llvm-cov thresholds | cpp-code-coverage | coverage is reported at least once |
| clang-tidy and clang-format gates | cpp-formatting-and-static-analysis | the baseline compiles warning-free |
| clangd and editor wiring | cpp-development-environment | `compile_commands.json` exists |
| compiler and standard matrix jobs | cpp-ci-cd | the repository is pushed |

## Rules
- Never compile into the source tree; prefer one gitignored build directory per configuration.
- Never ship a baseline build without `-Werror`; silence one warning with a written reason instead of turning the gate off.
- Never let the C++ standard be implicit; the exact standard appears in both the build file and the README, with compiler extensions off.
- Never place a private header in the public header directory, and never add third-party code during setup → cpp-dependency-management.
- Never add sanitizer, coverage, or analyzer flags to the default configuration; they are separate configurations.
- Prefer recording compiler, CMake or Meson, and Ninja versions in the README so a fresh session reproduces the same build.

## Done when
- `git ls-files` lists the public header directory (or documents its deliberate absence for a tool), `src/`, `tests/`, and `README.md`, with no object or binary files tracked.
- A fresh clone built with only the README commands exits 0 with zero warnings while `-Werror` is present.
- The README names the standard, the compiler and version, and exactly one configure, build, and test command.
- `compile_commands.json` is produced by the documented configure command.
- `git status` is clean after a full build, proving every artifact path is ignored.
- Deferred concerns are listed as next steps with their owning skills and none of their flags are in the default build.
