---
name: c-cmake
description: Use when configuring C projects with CMake. Covers target-based style, interface and include directories, compile features and standards, options and toolchain files, find_package and pkg-config interop, install and export rules, CTest wiring. Not for build-system choice (see c-build-system-selection), pkg-config file authoring (see c-libraries-and-packaging), cross toolchains (see c-cross-compilation).
---

# Modern Target-Based CMake

## Scope
In: `CMakeLists.txt` structure for C projects — target creation and usage-requirement scoping, library kinds, standard selection, cache options, dependency lookup, install and export rules, CTest wiring, preset files, out-of-source builds.
Out (see other skills): build-system choice → c-build-system-selection; what each compiler or linker flag means → c-compiler-linker-usage; `.pc` authoring and soname policy → c-libraries-and-packaging; toolchain files and target triplets → c-cross-compilation; CI job matrices → c-ci-cd; vendoring and pinning policy → c-dependency-management.

## Workflow
1. **Pin the floor and forbid in-source builds**: `cmake_minimum_required(VERSION 3.25)`, then `project(proj LANGUAGES C)`, then the guard from the skeleton below. Name the oldest CMake you actually test, not the newest you have installed; artifacts go in a gitignored `build-<cfg>/` directory, because an in-source build cannot be cleaned, cannot hold two configurations, and leaks objects into review.
2. **Set the standard per target** with `target_compile_features(tgt PUBLIC c_std_17)`. Use `CMAKE_C_STANDARD` with `CMAKE_C_STANDARD_REQUIRED ON` only as a tree-wide default; `CMAKE_C_EXTENSIONS OFF` is what makes the request `c17` rather than `gnu17`.
3. **Create the target, then attach its requirements** with `target_*` commands. Directory-scoped commands leak into every subdirectory and cannot be exported, so they never appear here.
4. **Choose the library kind** from the first table before writing any `add_library` call, then **choose the keyword per requirement**: consumers need it to compile → `PUBLIC`; only this target's own sources need it → `PRIVATE`; an interface-only target takes `INTERFACE` and nothing else.
5. **Expose knobs as cache variables**: `option()` for booleans, `CACHE STRING` plus `set_property(CACHE ... STRINGS ...)` for choices. Name them `<PROJECT>_<FEATURE>`, and echo the resolved values once with `message(STATUS ...)`.
6. **Look up dependencies** in the order the lookup table gives, and use `add_subdirectory` only for vendored code; always keep the imported target, never the raw `*_LIBRARIES` or `*_INCLUDE_DIRS` lists.
7. **Wire tests with the code**: `include(CTest)` at the top level, one `add_test(NAME ... COMMAND ...)` per suite, run through `ctest --test-dir build --output-on-failure`.
8. **Install only what a consumer needs**: `install(TARGETS ... EXPORT ...)` plus a generated package config file, and add `CMakePresets.json` (`configurePresets` with generator, `binaryDir: ${sourceDir}/build/${presetName}`, `cacheVariables`, optional `toolchainFile`; one `buildPresets` and one `testPresets` entry per configure preset; `hidden: true` on the inherited base preset) so the matrix is one reviewable file instead of shell history. A private application gets no install rules at all.
9. **Verify**: fresh configure, verbose build, CTest, staged install, then `find_package` the staged tree from a throwaway project.

## Target kinds and keyword scoping
| Kind | Use when | Check |
|---|---|---|
| `STATIC` | one executable consumes it, or you ship a single file | archive only, no soname |
| `SHARED` | several binaries share it, or it is a plugin host | set `VERSION` and `SOVERSION` → c-libraries-and-packaging |
| `INTERFACE` | header-only macros, generated include paths, flag bundles | `add_library` takes no sources, so every requirement uses `INTERFACE` |

| Requirement | Keyword | Why |
|---|---|---|
| Public header directory | `PUBLIC` | consumers must get the include path or they fail to compile |
| Private headers, internal `-D` defines | `PRIVATE` | compiled into this target only, not exported |
| Dependency whose types appear in public headers | `PUBLIC` | propagates into the exported target file |
| Threads or a vendored helper the consumers never see | `PRIVATE` | on the link line, absent from the interface |

## Skeleton
```cmake
cmake_minimum_required(VERSION 3.25)
project(proj VERSION 1.2.0 LANGUAGES C)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_BINARY_DIR)
  message(FATAL_ERROR "In-source build; use cmake -S . -B build")
endif()
include(CTest)

option(PROJ_BUILD_TESTS "Build the test suite" ${PROJECT_IS_TOP_LEVEL})
option(PROJ_ENABLE_TLS "Thread-local storage backend" ON)
set(PROJ_BACKEND "posix" CACHE STRING "Event backend")
set_property(CACHE PROJ_BACKEND PROPERTY STRINGS posix poll)

add_library(proj src/loop.c src/backend_${PROJ_BACKEND}.c)
add_library(proj::proj ALIAS proj)
target_include_directories(proj
  PUBLIC  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
          $<INSTALL_INTERFACE:include>
  PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_compile_features(proj PUBLIC c_std_17)
target_compile_options(proj PRIVATE -Wall -Wextra -Wpedantic -Werror)
target_compile_definitions(proj PRIVATE $<$<BOOL:${PROJ_ENABLE_TLS}>:PROJ_HAVE_TLS=1>)
if(PROJ_BUILD_TESTS)
  add_executable(test_loop tests/test_loop.c)
  target_link_libraries(test_loop PRIVATE proj::proj)
  add_test(NAME loop COMMAND test_loop)
endif()
```

## Dependency lookup
| Upstream ships | Command | Use the result as |
|---|---|---|
| a `*Config.cmake` package | `find_package(Pkg CONFIG REQUIRED)` | `Pkg::Pkg` |
| only a `.pc` file | `find_package(PkgConfig REQUIRED)` then `pkg_check_modules(Pkg REQUIRED IMPORTED_TARGET pkg-name)` | `PkgConfig::Pkg` |
| nothing usable | write `cmake/FindPkg.cmake`, add `${CMAKE_CURRENT_LIST_DIR}/cmake` to `CMAKE_MODULE_PATH` | an imported target you create there |

## Install, export, and presets
```cmake
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
set(PROJ_CMAKE_DIR ${CMAKE_INSTALL_LIBDIR}/cmake/proj)
install(TARGETS proj EXPORT projTargets RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
        LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR} ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(DIRECTORY include/proj DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(EXPORT projTargets NAMESPACE proj:: DESTINATION ${PROJ_CMAKE_DIR})
write_basic_package_version_file(projConfigVersion.cmake COMPATIBILITY SameMajorVersion)
configure_package_config_file(cmake/projConfig.cmake.in ${CMAKE_CURRENT_BINARY_DIR}/projConfig.cmake
  INSTALL_DESTINATION ${PROJ_CMAKE_DIR})
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/projConfig.cmake projConfigVersion.cmake
        DESTINATION ${PROJ_CMAKE_DIR})
```
```sh
cmake --preset dev && cmake --build --preset dev && ctest --preset dev
cmake --install build/dev --prefix /tmp/stage   # consumers then use CMAKE_PREFIX_PATH
```

## Rules
- Never configure in the source directory; the `FATAL_ERROR` guard makes `cmake -S . -B .` fail with the correct command.
- Never use `file(GLOB)` or `file(GLOB_RECURSE)` for sources: added files do not trigger a reconfigure and silently miss the build. List them explicitly; `CONFIGURE_DEPENDS` reduces the window, it does not close it.
- Never call `include_directories`, `add_definitions`, `link_directories`, or `link_libraries`; use the `target_*` equivalents so requirements travel with the target.
- Never set `CMAKE_C_FLAGS` or `CMAKE_BUILD_TYPE` inside a `CMakeLists.txt`; per-target options go in `target_compile_options`, the build type and user flags come from a preset or the configure line.
- Never mix the plain and keyword signatures of `target_link_libraries` on one target; CMake rejects it and the usual workaround hides real dependencies.
- Never write `${CMAKE_SOURCE_DIR}` or any absolute path into a public interface; public includes are `$<BUILD_INTERFACE:...>` plus `$<INSTALL_INTERFACE:...>` or nothing.
- Never hardcode `lib` or `include` in install destinations; use the `GNUInstallDirs` variables, and never `install()` a target whose public headers are not installed with it.
- Prefer `cmake --build` and `cmake --install` over invoking the generator directly, and prefer an alias such as `proj::proj` so in-tree and installed targets are used identically.
- Never export a target that has no usage requirements to export, and never hand-write a `projConfig.cmake` body that re-searches dependencies the exported targets already carry.

## Done when
- `cmake -S . -B build` on a clean clone configures with no deprecation warning and `git status --porcelain` is empty afterwards, and `grep -nE 'include_directories|link_directories|add_definitions|file\(GLOB|set\(CMAKE_C_FLAGS' CMakeLists.txt` returns nothing.
- A throwaway project doing only `find_package(proj REQUIRED)` and `target_link_libraries(app PRIVATE proj::proj)` compiles against the staged prefix via `-DCMAKE_PREFIX_PATH=/tmp/stage`.
- `ctest --test-dir build --output-on-failure` runs every suite and exits 0.
- `cmake --list-presets` lists the presets, each named preset configures, builds, and tests, and every `option()` and cache variable is documented in the README with its default.

