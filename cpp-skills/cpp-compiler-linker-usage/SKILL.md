---
name: cpp-compiler-linker-usage
description: Use when configuring compiler and linker behavior for C++ builds. Covers warning coverage and -Werror policy, optimization levels and profiles, LTO, symbol visibility, sanitizer build flags, link models and runtime libraries, response files and build speed. Not for sanitizer interpretation workflows (see cpp-sanitizers-and-dynamic-analysis), measured optimization work (see cpp-benchmarking), cross-target sysroots (see cpp-cross-compilation).
---

# Compiler and Linker Configuration

## Scope
In: warning coverage and `-Werror` policy, optimization levels and profile-guided optimization, link-time optimization, symbol visibility flags, the flags sanitizers require at build time, link models and runtime-library selection, response files, and build-speed flags.
Out (see other skills): sanitizer report interpretation and CI placement → cpp-sanitizers-and-dynamic-analysis; measured optimization and regression gates → cpp-benchmarking; sysroots and target toolchains → cpp-cross-compilation; compiler and SDK selection → cpp-toolchain-management; where flags live in build files → cpp-cmake, cpp-meson-ninja, cpp-make-and-legacy-builds; export-macro and ABI evolution policy → cpp-abi-and-binary-compatibility.

## Workflow
1. **Set the warning baseline** from the table for every compiler in the matrix. GCC and Clang do not share `-Wall` contents; enable the union of both and subtract named noisy checks rather than shrinking the set per compiler.
2. **Gate with `-Werror`** in the default configuration. Silence one warning with `-Wno-error=<name>` plus a written reason; never drop the gate or add `-w`.
3. **Pick optimization per configuration**: `-O0 -g` debug; `-Og` when debug builds must approximate release codegen; `-O2` release default; `-O3` only with a measured reason; `-Os`/`-Oz` when size dominates. Never enable `-ffast-math` or `-Ofast` unless the numerical contract allows reassociation → cpp-scientific-and-numerical-computing.
4. **Decide LTO separately from optimization**: release only; ThinLTO for Clang, `-flto=auto` for GCC 12+. Expect latent ODR violations to surface at link time → cpp-abi-and-binary-compatibility; budget link memory before enabling it in CI.
5. **Default visibility to hidden** for libraries (`-fvisibility=hidden -fvisibility-inlines-hidden`) and export deliberately; the export-macro design belongs to cpp-libraries-and-packaging.
6. **Add sanitizer build flags** per the table; a sanitizer is a separate configuration, never release flags plus one extra switch.
7. **Fix the link model**: one runtime library per process (Linux: libstdc++ or libc++, not both; Windows: `/MD` or `/MT`, not both); static link order matters — libraries after the objects that need their symbols, and use `-Wl,--start-group` only for genuine cycles.
8. **Verify**: warnings-clean `-Werror` build; `nm -D --defined-only` on the shared library lists only intended exports; `ldd` (or `dumpbin /dependents`) shows the intended runtime library; a deliberate out-of-bounds test trips the sanitizer configuration.

## Warning baseline and -Werror policy
| Flag group | GCC | Clang | Policy |
|---|---|---|---|
| `-Wall -Wextra -Wpedantic` | yes | yes, different contents | always on, both compilers |
| `-Wshadow -Wnon-virtual-dtor -Wold-style-cast -Wcast-qual -Wuseless-cast` | yes | yes | on for new code; triage legacy per directory |
| `-Wconversion -Wsign-conversion` | yes | yes | on except in numeric code; record exemptions |
| `-Wdangling-reference` | GCC 13+ | n/a | on; suppress known false positives per site, never project-wide |
| `-Wstringop-overflow -Warray-bounds` | yes | partial | on; they catch real UB — demote with `-Wno-error=` only with a bug link |
| `-Wno-unknown-warning-option` | — | yes | Clang only, so one shared flag list works on both |
| MSVC parity | — | — | `/W4 /permissive- /WX`; map warnings one by one, `/permissive-` is not optional |

## Optimization, PGO, and LTO
| Goal | GCC | Clang | MSVC |
|---|---|---|---|
| Debug | `-O0 -g -fno-omit-frame-pointer` | same | `/Od /Zi /RTC1` |
| Release | `-O2` | `-O2` | `/O2` |
| Size | `-Os` | `-Oz` | `/O1` |
| LTO | `-flto=auto` (GCC 12+), link with the same compiler | `-flto=thin` | `/GL` + `/LTCG` |
```sh
# PGO: profile a representative workload, then rebuild. GCC 12+ and Clang 13+
# both support this shape; keep the profile beside the release configuration.
g++ -O2 -fprofile-generate=prof/ src/*.cpp -o app-instr
./app-instr workload.data && g++ -O2 -fprofile-use=prof/ -fprofile-correction src/*.cpp -o app
# Clang: clang++ -fprofile-instr-generate, then `llvm-profdata merge -output=default.profdata default.profraw`,
# then rebuild with -fprofile-use=default.profdata.
```
- PGO pays only when the training workload matches production; a mismatched profile is worse than `-O2`.
- LTO changes inlining and can expose ODR violations as link errors; fix the violation, never downgrade to `-O2` to hide it.

## Sanitizer build flags
| Sanitizer | Build flags | Constraints |
|---|---|---|
| ASan | `-fsanitize=address -fno-omit-frame-pointer -g -O1` | combine with UBSan; do not `LD_PRELOAD` ASan onto uninstrumented binaries |
| UBSan | `-fsanitize=undefined -fno-sanitize-recover=all -g` | add `-fsanitize=implicit-conversion` separately; it is noisy |
| TSan | `-fsanitize=thread -g -O1` | never with ASan; all translation units and libraries must be instrumented |
| MSan | `-fsanitize=memory -fsanitize-memory-track-origins -fno-omit-frame-pointer` | requires libc++ and fully instrumented dependencies; GCC has no MSan |
Link models: Linux picks one standard library per process (libstdc++ or libc++); `_GLIBCXX_USE_CXX11_ABI=0` only when a non-negotiable prebuilt dependency forces it. Windows `/MD` when anything else in the process loads a `/MD` DLL; mixing `/MT` and `/MD` in one process is a defect, not a configuration.

## Build speed and response files
- `-MMD -MP` always; without it, correct `-j` builds are impossible → cpp-make-and-legacy-builds.
- `ccache` or `sccache` in front of the compiler; record the cache key (compiler path, flags) so CI hits it → cpp-ci-cd.
- `-gsplit-dwarf` when `-g` dominates link time and disk; pair with ThinLTO for large debug builds.
- Diagnose slow translation units with `clang++ -ftime-trace` or `g++ -ftime-report`; fix by trimming includes → cpp-code-organization before adding hardware.
- Windows command lines over ~32k characters need response files: `cl /@ops.rsp`, `link /@link.rsp`; CMake and Ninja generate them automatically (`/MANIFEST:NO` is unrelated — do not confuse the two Windows workarounds).

## Rules
- Never ship a default configuration without `-Werror`; demote one warning with `-Wno-error=<name>` and a written reason instead.
- Never mix GCC and Clang objects, or libstdc++ and libc++ objects, in one link; pick one per configuration.
- Never mix `/MD` and `/MT` (or two standard libraries on Linux) inside one process.
- Never enable sanitizers, coverage instrumentation, or PGO training in the release configuration; each is its own build directory.
- Never enable `-ffast-math`, `-Ofast`, or `-fno-strict-aliasing` project-wide; the first changes floating-point semantics, the last disables a core optimizer assumption.
- Prefer hidden visibility as the default for libraries; exported symbols are an explicit, reviewed decision.
- Prefer identical flag names across GCC and Clang where semantics match, with `-Wno-unknown-warning-option` on Clang to keep one list.

## Done when
- A clean build of every configuration exits 0 with `-Werror` present and zero warnings.
- `nm -D --defined-only` on each shared library lists only the intended exports; everything else is hidden.
- `ldd` (Linux) or `dumpbin /dependents` (Windows) shows exactly one C++ runtime library per binary.
- The sanitizer configuration compiles with the table's flags and a deliberate memory-error test produces a sanitizer report.
- The flag set is recorded per configuration in the build files, and every `-Wno-error=` or ABI override carries a written reason.

</parameter>
<parameter=path>
/workspace/cpp-skills/cpp-compiler-linker-usage/SKILL.md