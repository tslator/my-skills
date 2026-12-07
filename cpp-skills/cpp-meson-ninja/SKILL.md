---
name: cpp-meson-ninja
description: Use when configuring Meson projects and using Ninja as the build executor for C++. Covers meson.build layout, dependency discovery with pkg-config and subprojects, cross files, options and features, Ninja workflows and logs. Not for CMake projects (see cpp-cmake), vendor Makefiles (see cpp-make-and-legacy-builds), toolchain selection (see cpp-toolchain-management).
---

# Meson and Ninja

## Scope
In: `meson.build` layout for C++ projects, `project()` and `default_options`, dependency discovery with pkg-config and subprojects/wrap, `meson.options` feature options, cross files, and the Ninja execution and diagnostics workflow behind `meson compile`/`meson test`.
Out (see other skills): CMake builds → cpp-cmake; vendor Makefiles and migration away from them → cpp-make-and-legacy-builds; compiler, standard-library, and SDK selection → cpp-toolchain-management; warning, optimization, and sanitizer flag policy → cpp-compiler-linker-usage; sysroot and remote-target strategy → cpp-cross-compilation; third-party intake policy and licenses → cpp-dependency-management; test framework choice → cpp-test-frameworks; pipeline layout → cpp-ci-cd.

## Workflow
1. **Confirm Meson is the chosen system.** A CMake repo → cpp-cmake; a vendor Makefile → cpp-make-and-legacy-builds. Never mix build systems in one project.
2. **Declare the root project** with `project('name', 'cpp', version: '1.2.0', default_options: [...])` including `cpp_std=c++20`; Meson never defaults the C++ standard silently. Require Meson ≥ 1.1 so options live in `meson.options` (it replaced `meson_options.txt`).
3. **Lay out one `meson.build` per directory.** Each module builds its library and returns a dependency object via `declare_dependency()`; the parent consumes it with `subdir()` results. No module hardcodes another module's include paths.
4. **Discover dependencies with `dependency()`**, never with manual include or link flags. Try pkg-config first with a subproject fallback: `dependency('fmt', version: '>=11.0', fallback: ['fmt', 'fmt_dep'])`. Populate wraps with `meson wrap install <name>`, never by hand-copying sources into `subprojects/`.
5. **Model optional features as feature options** (`type: 'feature'`) in `meson.options` and consume them with `get_option('x').allowed(...)`; `auto` resolves via `dependency(required: false)`.
6. **Register tests with `test()`** next to the code they cover, passing the built executable; framework-specific wiring → cpp-test-frameworks. Run them with `meson test -C build`.
7. **Cross-build with a cross file**, not environment hacks: `[binaries]` plus `[properties]` for the target, then `meson setup build-arm --cross-file arm-linux.txt`. Sysroot procurement and CI matrices → cpp-cross-compilation.
8. **Drive the build through Meson, diagnose with Ninja.** Day-to-day: `meson compile -C build`, `meson test -C build`. When something is wrong, drop to `ninja -C build -d explain` and the logs under `build/meson-logs/`.
9. **Verify**: a clean clone builds and tests with `meson setup build && meson compile -C build && meson test -C build`, and a no-op rebuild reports "no work to do".

## Project declaration and options
```meson
project('myproj', 'cpp',
  version: '1.2.0',
  default_options: ['cpp_std=c++20', 'warning_level=3', 'werror=true'])

# meson.options (Meson >= 1.1)
option('tests', type: 'feature', value: 'auto', description: 'build tests')
option('gui',  type: 'feature', value: 'disabled')
```
Set `werror=true` in the default options only if the flag policy skill says so → cpp-compiler-linker-usage. Keep per-target flags minimal; Meson's `cpp_std` per target overrides the project default when one module needs a newer mode.

## Dependency discovery
| Situation | Call | Notes |
|---|---|---|
| System library with a `.pc` file | `dependency('zlib')` | pkg-config is the default backend; version ranges enforced at configure time |
| No system package; build from source | `dependency('fmt', fallback: ['fmt', 'fmt_dep'])` | falls back to `subprojects/fmt` via its wrap file |
| Wrap available upstream | `meson wrap install fmt` | records URL and hash — provenance for cpp-dependency-management |
| Header-only or oddball lib | `declare_dependency(...)` in its own `meson.build` | last resort; document why pkg-config failed |

Module pattern:
```meson
# src/support/meson.build
support = static_library('support', ['log.cpp', 'net.cpp'],
  dependencies: [fmt_dep])
support_dep = declare_dependency(
  link_with: support, include_directories: include_directories('include'))
```

## Cross files
```ini
# arm-linux.txt
[binaries]
cpp = 'arm-linux-gnueabihf-g++'
strip = 'arm-linux-gnueabihf-strip'

[properties]
sys_root = '/opt/sysroots/arm'

[built-in options]
# host machine identity replaces the old [host_machine] table style
```
Then `meson setup build-arm --cross-file arm-linux.txt`. Native build tools that must run on the host (code generators) are declared with `native: true` dependencies, never invoked from the target compiler.

## Ninja workflow
```sh
meson setup build --buildtype=debug       # configure; re-run only after option changes
meson compile -C build                    # build (wraps ninja -C build)
meson test -C build --print-errorlogs     # run the suite
meson configure build -Dgui=enabled       # change an option in place
meson introspect build --targets          # what would be built, and why
ninja -C build -d explain                 # why is this target rebuilding?
ninja -C build -t targets all             # raw ninja target list
meson logs -C build                         # configure/test logs (build/meson-logs/)
```
Ninja prints the failing compiler command verbatim; read it instead of rerunning with `-v`. Use `ninja -j N` only to fight CI CPU limits — the default parallelism is already core-count based.

## Rules
- Never invoke the compiler or linker directly and never hand-edit `build.ninja`; both are generated and the next configure overwrites them.
- Never pass `-I`/`-l` strings as raw compiler args when a `dependency()` or `declare_dependency()` exists; raw args defeat pkg-config version checks.
- Never copy third-party sources into `subprojects/` without a `.wrap` file recording URL and hash.
- Never hardcode compiler paths in `meson.build`; compilers come from cross files, `--cpp`, or machine config → cpp-toolchain-management.
- Never leave the C++ standard implicit; `cpp_std` appears in `default_options` or every relevant target.
- Prefer `meson test` over calling test executables by hand; only `meson test` records logs and supports suites and reruns.

## Done when
- `meson setup build && meson compile -C build && meson test -C build` exits 0 on a clean clone with only pkg-config-visible system deps installed.
- `meson introspect build --targets` lists one library or executable per module, and no target carries raw `-I`/`-l` strings for third-party code.
- Every third-party dependency resolves through `dependency()`, with a wrap file present in `subprojects/` for each fallback.
- A cross configuration builds with only `meson setup --cross-file <file>` plus `meson compile`.
- After a completed build, `ninja -C build` reports "no work to do", proving dependency generation is intact.
