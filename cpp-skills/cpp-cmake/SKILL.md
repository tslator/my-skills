---
name: cpp-cmake
description: Use when defining or modernizing CMake builds for C++ projects. Covers target-based CMakeLists, presets, toolchain files, find_package and FetchContent, generator expressions, install and export rules, test integration. Not for legacy Make maintenance (see cpp-make-and-legacy-builds), Meson projects (see cpp-meson-ninja), compiler flag policy (see cpp-compiler-linker-usage), package publication (see cpp-libraries-and-packaging).
---

# CMake

## Scope
In: CMakeLists.txt structure for C++ projects, target design and dependency visibility, CMakePresets.json, third-party discovery with `find_package` versus `FetchContent`, generator expressions, install/export rules, CTest wiring.
Out (see other skills): choosing CMake over another build system → cpp-project-setup; which flags targets carry (warnings, `-Werror`, LTO, sanitizers) → cpp-compiler-linker-usage; Conan/vcpkg intake policy → cpp-dependency-management; publishing consumable packages and soversion → cpp-libraries-and-packaging; Makefile maintenance → cpp-make-and-legacy-builds; Meson builds → cpp-meson-ninja; sysroot and target strategy → cpp-cross-compilation; pipeline layout → cpp-ci-cd; test framework selection and discovery details → cpp-test-frameworks.

## Workflow
1. **Confirm CMake is the chosen system.** A Meson repo → cpp-meson-ninja; a vendor or legacy Makefile → cpp-make-and-legacy-builds. Never mix two build systems in one project.
2. **Set the version floor** with a compat range: `cmake_minimum_required(VERSION 3.28...3.31)`. The lower bound is the oldest CMake your team and CI run; never keep a pre-3.15 floor — the target-model behavior this skill relies on is broken there.
3. **Declare the project**: `project(name VERSION 1.2.0 LANGUAGES CXX)`, then `set(CMAKE_CXX_STANDARD 20)`, `set(CMAKE_CXX_STANDARD_REQUIRED ON)`, `set(CMAKE_EXPORT_COMPILE_COMMANDS ON)` (clangd needs it → cpp-development-environment).
4. **Model everything as targets**, one library or executable per module boundary (→ cpp-code-organization). All propagation goes through `target_*` commands with explicit visibility; directory-scope propagation commands are banned (see Rules).
5. **Pick a dependency mechanism per library** from the dependency table: `find_package` for system or package-manager installs, `FetchContent` for source pinning. Cache coordination → cpp-ci-cd.
6. **Express per-configuration behavior as generator expressions**, not `if(CMAKE_BUILD_TYPE)` blocks, so multi-config generators (MSVC, Ninja Multi-Config) behave identically.
7. **Add presets** (`CMakePresets.json`, schema version ≥ 6): a hidden `base` preset with generator and binaryDir, one configure preset per configuration, matching build and test presets. Humans and CI invoke the same preset names.
8. **Wire tests**: `enable_testing()` plus `add_test()` under `tests/`; framework-specific discovery such as `gtest_discover_tests` → cpp-test-frameworks.
9. **Add install/export only for consumable libraries**: `GNUInstallDirs` destinations, one EXPORT target set, package config generation → cpp-libraries-and-packaging. Executables install the binary only.
10. **Verify**: from a clean clone, `cmake --preset <name>` configures, `cmake --build --preset <name>` builds, `ctest --preset test` passes, and no target references paths outside the source and build trees.

## Target design
| Command | Use it for | Pitfall it avoids |
|---|---|---|
| `add_library(support STATIC log.cpp net.cpp)` written with an explicit kind | internal library | the default shared/static switch surprising consumers |
| `add_library(myproj::support ALIAS support)` | names consumers link against | raw lowercase target names leaking across directories |
| `target_compile_features(support PUBLIC cxx_std_20)` | the standard travels with the target | consumers silently building against an older mode |
| `target_link_libraries(app PRIVATE support)` | link-time-only need | `PUBLIC` when headers never expose the dependency |
| `target_include_directories(support PUBLIC $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include> $<INSTALL_INTERFACE:include>)` | exported headers | bare `${CMAKE_SOURCE_DIR}` paths baked into exports |

Visibility rule: `PUBLIC` means "your consumers need this too", `PRIVATE` means implementation detail, `INTERFACE` is for header-only libraries (`add_library(hdr INTERFACE)`). Wrong visibility is the top cause of downstream link and ODR failures.

## Finding dependencies
| Situation | Mechanism | Rule |
|---|---|---|
| System install, or Conan/vcpkg toolchain active | `find_package(fmt 10 CONFIG REQUIRED)` | prefer CONFIG mode whenever the package ships a config file |
| Pin a source version, no package manager | `FetchContent` | `GIT_TAG` is a tag or full SHA, never a branch |
| Optional feature | `option()` + `find_package(QUIET)` | on miss, `message(FATAL_ERROR ...)` naming the option that requested it |

```cmake
include(FetchContent)
FetchContent_Declare(fmt
  GIT_REPOSITORY https://github.com/fmtlib/fmt
  GIT_TAG        11.0.2)              # tag or SHA, never a branch
FetchContent_MakeAvailable(fmt)
target_link_libraries(support PRIVATE fmt::fmt)
```
Point `FETCHCONTENT_BASE_DIR` (via preset cache variable) at a machine-level cache so downloads and builds survive across build directories.

## Presets
```json
{
  "version": 6,
  "configurePresets": [
    { "name": "base", "hidden": true, "generator": "Ninja Multi-Config",
      "binaryDir": "${sourceDir}/build/${presetName}" },
    { "name": "dev", "inherits": "base" },
    { "name": "rel", "inherits": "base",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "RelWithDebInfo" } }
  ],
  "buildPresets": [ { "name": "dev", "configurePreset": "dev" } ],
  "testPresets": [ { "name": "test", "configurePreset": "dev",
                     "output": { "outputOnFailure": true } } ]
}
```
Compilers are pinned in presets (`"cacheVariables": { "CMAKE_CXX_COMPILER": "clang++" }`) or a toolchain file passed as `toolchainFile`; toolchain choice itself → cpp-toolchain-management.

## Install and export
```cmake
include(GNUInstallDirs)
install(TARGETS support EXPORT supportTargets
        RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
        LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
        ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(EXPORT supportTargets NAMESPACE myproj::
        DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/support)
```

## Rules
- Never use `include_directories`, `link_libraries`, or `add_definitions`; every propagation is a `target_*` command with explicit visibility.
- Never use `file(GLOB ...)` for source lists; list sources explicitly so a new file forces a reconfigure.
- Never pin a `FetchContent` `GIT_TAG` to a branch name or `master`.
- Never write `if(CMAKE_BUILD_TYPE)` around compile behavior; use generator expressions such as `$<$<CONFIG:Debug>:...>` and `$<$<CXX_COMPILER_ID:MSVC>:/utf-8>`.
- Never hardcode install destinations; `GNUInstallDirs` variables only.
- Never set `CMAKE_BUILD_TYPE` inside CMakeLists; it comes from a preset or the command line.
- Prefer presets as the single source of build invocations; the README and CI call `cmake --preset`, never raw generator commands.

## Done when
- A clean clone configures, builds, and tests with only `cmake --preset`, `cmake --build --preset`, and `ctest --preset` commands copied from the README.
- `grep -E "include_directories|link_libraries|add_definitions|file\\(GLOB" CMakeLists.txt */CMakeLists.txt` finds nothing.
- Every library target states its standard via `target_compile_features` and every exported include path uses `BUILD_INTERFACE`/`INSTALL_INTERFACE`.
- `CMakePresets.json` exists, and CI and README reference identical preset names.
- For a consumable library: after `cmake --install build/dev --prefix /tmp/stage`, a separate scratch project finds it with `find_package(<name> CONFIG REQUIRED)` and links an alias target.
