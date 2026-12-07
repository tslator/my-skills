---
name: cpp-configuration-management
description: Use when separating compile-time options, generated configuration, and runtime settings in a C++ project. Covers CMake option layers, configure_file and generated headers, runtime settings sources, feature detection macros, documented configuration contract. Not for secret storage or rotation (out of scope for this area), build-system option syntax (see cpp-cmake), interface contracts (see cpp-api-and-library-design).
---

# C++ Configuration Management

## Scope
In: the three configuration layers (compile-time options, build-time generated headers, runtime settings), which layer each knob belongs to, generated config headers and their placement, feature-detection macros, runtime settings precedence and loading, and the documented configuration contract.
Out (see other skills): CMake option and cache syntax itself → cpp-cmake; project layout and standard baseline → cpp-project-setup; public interface contracts → cpp-api-and-library-design; toolchain and SDK selection → cpp-toolchain-management; secret storage or rotation → out of scope for this area; preset and cache file mechanics → cpp-cmake.

## Workflow
1. **Inventory every knob** the project reads or exposes: `option()` calls, `#ifdef` guards, environment variables read in code, config-file keys. A knob with no owner in this inventory is undocumented configuration; fix it or delete it.
2. **Assign each knob to exactly one layer** using the layer table. The test is what must change when the value changes: rebuild → compile-time; reconfigure → generated header; nothing → runtime. A knob in two layers is a bug; pick one and delete the other path.
3. **Name compile-time options with a project prefix** (`MYPROJ_ENABLE_X`, never bare `ENABLE_X`) so they cannot collide with a dependency's cache entries, and give every `option()` a one-line docstring that appears in `cmake-gui` and `ccmake`.
4. **Generate configuration headers with `configure_file`** from a `.in` template using `@VAR@` substitution, into `${CMAKE_BINARY_DIR}/generated/`, exposed through `$<BUILD_INTERFACE>` include dirs. Never write a generated header into the source tree.
5. **Prefer feature-test macros over hand-rolled detection**: compiler and standard-library feature-test macros (`__cpp_concepts`, `__cpp_impl_coroutine`) beat custom `HAVE_*` checks. Only when no macro exists, run `check_cxx_source_compiles` and emit the result into the generated header.
6. **Fix the runtime precedence** as CLI flag > environment variable > config file > compiled default, and load settings once at the composition root into a validated struct. Code below the root receives the struct by reference; it never calls `getenv` itself.
7. **Validate at startup, fail closed**: parse the whole settings struct before any work begins, report every invalid key in one message, and exit non-zero on an unknown key rather than silently ignoring it.
8. **Write the configuration contract** into the docs: one table with knob, layer, default, effect, and who may change it. This table is what consumers and packagers rely on.
9. **Verify**: reconfigure with each option toggled and the build still passes; change one runtime setting and confirm no rebuild was needed; grep the sources to confirm `getenv` appears only in the settings loader.

## Which layer owns a knob
| Layer | Value known when | Changing it costs | Examples |
|---|---|---|---|
| Compile-time option (`option()`, `#ifdef`) | configure time, and it changes the binary's contents or exported symbols | rebuild | optional features (`MYPROJ_WITH_TLS`), static vs shared, profiling hooks |
| Generated header (`configure_file`) | configure time, discovered not chosen | reconfigure | version string, install paths, results of `check_cxx_source_compiles` |
| Runtime setting | program start | nothing | log level, worker count, endpoints, file paths |

Never put a value in the generated header that a packager must change without recompiling (paths belong to runtime or install-time relocation); never expose a compile-time feature as a runtime flag that silently does nothing.

## Generated header pattern
```cmake
configure_file(
  "${CMAKE_CURRENT_SOURCE_DIR}/include/myproj/config.h.in"
  "${CMAKE_BINARY_DIR}/generated/myproj/config.h"
)
target_include_directories(myproj PUBLIC
  $<BUILD_INTERFACE:${CMAKE_BINARY_DIR}/generated>
  $<INSTALL_INTERFACE:include>)
```
```c
// config.h.in — @VAR@ substitution only; avoid #cmakedefine unless a
// tri-state (ON/OFF/unset) genuinely matters.
#define MYPROJ_VERSION_STRING "@PROJECT_VERSION@"
#define MYPROJ_HAS_STD_JTHREAD @MYPROJ_HAS_STD_JTHREAD@
```
Guard every generated macro at point of use with a named fallback, and keep one header per concern (version, features, paths) so consumers include only what they need.

## Runtime settings sources
| Source | Rule |
|---|---|
| CLI flags | highest precedence; only flags the operator uses interactively, not a config file in disguise |
| Environment variables | prefix them (`MYPROJ_LOG_LEVEL`); read them in exactly one loader function |
| Config file | one format, parsed into the settings struct; unknown keys are an error by default |
| Compiled defaults | live beside the struct definition, not scattered at use sites |

## Rules
- Never let one knob be readable from two layers; a value with two sources of truth always disagrees eventually.
- Never write generated headers into the source tree or commit them; they live under the build directory only.
- Never expose unprefixed cache options; every `option()` name starts with the project's prefix.
- Never call `getenv` or open a config file outside the settings loader; deep reads make precedence untestable.
- Never invent a `HAVE_*` macro when a standard feature-test macro answers the question.
- Prefer failing loudly on unknown or invalid runtime keys over defaulting them silently.
- Prefer `@VAR@` substitution over `#cmakedefine`; tri-state macros are the exception and need a comment.
- Never store secrets in any layer this skill covers; that concern is out of scope for this area.

## Done when
- A configuration contract table exists in the docs listing every knob, its layer, default, and effect, and no knob in the code is missing from it.
- Every generated header is produced under the build directory; `git status` after a full configure is clean.
- Every `option()` is project-prefixed and carries a docstring.
- `grep -rn "getenv\|std::getenv" src/` matches only the settings loader, and the loader applies CLI > env > file > default precedence.
- Toggling each compile-time option and reconfiguring rebuilds cleanly; changing a runtime setting takes effect with no rebuild.
- No custom feature macro duplicates a standard feature-test macro.
