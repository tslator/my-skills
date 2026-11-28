---
name: c-compiler-linker-usage
description: Use when choosing compiler and linker options. Covers warning sets and warning-as-error, standard selection flags, optimization and debug levels, link-time optimization, static versus dynamic linking, rpath, linker scripts and symbol maps, response files. Not for hardening policy (see c-binary-hardening), sanitizer build matrices (see c-sanitizers-and-runtime-checks), cross toolchain setup (see c-cross-compilation).
---

# Compiler and Linker Usage

## Scope
In: which compiler and linker flags to use, what each costs, and how to keep GCC, Clang,
and MSVC roughly equivalent.
Out (see other skills): exploit-mitigation policy → c-binary-hardening, sanitizer flag
matrices → c-sanitizers-and-runtime-checks, foreign target toolchains →
c-cross-compilation, choosing the build tool → c-build-system-selection.

## Workflow
1. **Set the standard explicitly** (`-std=c17`, `-std=c11`, MSVC `/std:c17`). Never rely
   on a compiler default: defaults change between versions and silently change what is
   undefined behavior.
2. **Start from the widest warning set, then disable specific checks with a comment.**
   The reverse (opt-in warnings) never converges.
3. **Use `-Werror` in CI and in new code, not necessarily in a legacy tree.** Turning a
   warning into an error is a policy decision for the whole team; record exceptions.
4. **Compile and link with the same flags** (`-O2` at link time matters for LTO) and put
   every flag in one place in the build so all targets inherit it.
5. **Pick the optimization level from the build type, not from a hunch**: `-O0 -g` for
   debug, `-O2` for release, `-Os` for size-constrained targets. Never benchmark `-O0`.
6. **Verify** the effective command lines once per build system change: `make -n`,
   `ninja -t commands`, or `cmake --build . -- -v`, then confirm the flags actually
   reached the compiler.

## Baseline flag sets
| Purpose | GCC / Clang | MSVC |
|---|---|---|
| Standard | `-std=c17` | `/std:c17` |
| Warnings | `-Wall -Wextra -Wpedantic` | `/W4 /permissive-` |
| Extra useful warnings | `-Wshadow -Wconversion -Wcast-qual -Wstrict-prototypes -Wmissing-prototypes -Wold-style-definition -Wvla` | `/w14640 /w14242` |
| Treat warnings as errors | `-Werror` | `/WX` |
| Debug info | `-g3 -gdwarf-5` (or `-g`), `-fno-omit-frame-pointer` | `/Zi /Od` |
| Optimization | `-O2`, size: `-Os` | `/O2`, `/O1` |
| Separate sections (needed for `-ffunction-sections` dead-strip) | `-ffunction-sections -fdata-sections` + `-Wl,--gc-sections` | `/Gy /OPT:REF` |
| Declarations after statements, C89 legacy | not needed with `-std=c17` | n/a |

Add `-Wno-` flags only with an inline comment naming the exact diagnostic and why.

## Optimization and debug interaction
- `-O2` plus `-g` is debuggable; variables optimized away are the cost. Use `-Og` when
  stepping through hot code matters, `-O0` only when a debugger must see everything.
- `-O3` buys vectorization opportunities and code growth; measure before adopting.
- `-flto` (or `-flto=thin`) links across translation units: better inlining and dead-code
  removal, slower link, and it can expose previously invisible ODR and missing-prototype
  errors — fix those rather than dropping LTO. Pass `-flto` at compile **and** link.
- `-march=native`/`-mtune=native` is for the machine building the binary. Never ship it in
  a package; use an explicit target or runtime dispatch instead.
- `-ffast-math` changes IEEE semantics (see c-numeric-and-floating-point). Treat it as a
  per-file decision, never a global default.

## Static versus dynamic linking
| Situation | Choice |
|---|---|
| Single binary you deploy as one file, or a small tool | static |
| Library consumed by others, or several binaries share it | shared, with a versioned soname |
| Plugin loaded at runtime | shared (see c-dynamic-loading-plugins) |
| Reproducible container or appliance image | static, or shared with vendored paths |

Link order matters for static archives with GNU `ld`: libraries after the objects that
reference them; use `-Wl,--start-group ... --end-group` only for genuine cycles, or
`--as-needed` to drop unused shared dependencies.

## rpath, run paths, and finding libraries at runtime
- Debug the search path before editing it: `LD_DEBUG=libs ./prog`, `ldd ./prog`,
  `readelf -d ./prog | grep -i rpath`.
- Prefer `RPATH` semantics that are relocatable: `-Wl,-rpath,'$ORIGIN/../lib'` for
  self-contained trees. Use `RUNPATH` (default on modern linkers) so `LD_LIBRARY_PATH`
  still wins during testing.
- Never bake an absolute build-machine directory into an installed binary; that is what
  install-time relinking or `$ORIGIN` is for.

## Controlling exported symbols
- Default to hiding: `-fvisibility=hidden`, then mark the public API explicitly. This
  cuts link time, avoids symbol collisions with dependencies, and makes accidental
  exports visible.
- Use a linker version script (`-Wl,--version-script=exports.map`) or `-Wl,--dynamic-list`
  to pin the exported set and enable `--gc-sections` effectively.
- Check the result, do not assume it: `nm -D --defined-only libfoo.so` and
  `readelf -d libfoo.so`.

## Long command lines and reproducibility
- Response files (`@build/flags.rsp`, MSVC `/link @file`) keep Windows command lines under
  the length limit; CMake and Meson generate them automatically.
- Make builds reproducible with `-ffile-prefix-map=$PWD=.` and `-g0` or `-gsplit-dwarf`
  when debug paths leak; check with `strings` for absolute paths.
- Speed up rebuilds with ccache rather than lowering optimization.

## Rules
- Never compile C with a C++ compiler flag set, and never mix `-std=` values across one
  build.
- Never use `-Werror` without also fixing the compilers and versions that CI runs.
- Never enable `-flto` in release only; test the LTO build in CI.
- Never link a shared library without a soname, and never bump a soname without an ABI
  check (see c-release-and-versioning).
- Never add `-fomit-frame-pointer` to a build that must be profiled or unwound.
- Never leave `-march=native`, an absolute rpath, or a machine-specific `-I` path in a
  released build.

## Done when
- One place in the build defines warning, standard, and optimization flags, and every
  target inherits them.
- `make -n` (or equivalent) shows the intended flags on every compile and link line.
- `nm -D` on the built shared library lists only intended exports, and `readelf -d` shows
  no build-machine rpath.
- CI builds with `-Werror` on every compiler in the support matrix, and the release build
  uses the same optimization level as the tested build.
