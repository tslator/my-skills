---
name: cpp-toolchain-management
description: Use when selecting compatible compilers, standard libraries, SDKs, and target architectures and keeping them consistent across a team. Covers compiler and standard-library version matrices, SDK pinning, compiler rollout and regression triage, toolchain declaration files, developer machine parity. Not for writing the build itself (see cpp-cmake), warning and optimization flags (see cpp-compiler-linker-usage), embedded target bring-up (see cpp-embedded-project-setup).
---

# C++ Toolchain Management

## Scope
In: choosing the compiler set and standard library, pinning their exact versions, pinning platform SDKs, declaring the toolchain in files the build reads, rolling out compiler upgrades and triaging the regressions they expose, keeping developer machines and CI images equivalent.
Out (see other skills): build scripts and targets → cpp-cmake, cpp-meson-ninja; what individual flags mean → cpp-compiler-linker-usage; sysroots and triplets for foreign targets → cpp-cross-compilation; board bring-up → cpp-embedded-project-setup; editor wiring → cpp-development-environment; artifact verification and signing → cpp-reproducible-builds-and-supply-chain.

## Workflow
1. **Let the standard prune first**: the recorded C++ standard eliminates compilers before any other criterion — C++20 rules out GCC below 10 and Apple clang below 13; C++23 rules out everything below GCC 11, Clang 16, MSVC 17.something recent.
2. **Pick one standard library per binary**: libstdc++, libc++, or MSVC STL. On Linux a binary must not mix libstdc++ and libc++ objects; on Windows every linked object must share the MSVC toolset and `_ITERATOR_DEBUG_LEVEL`.
3. **Pin exact versions** of compiler, standard library, and SDK in a declaration file the build actually reads (table below) — not in a README sentence, and never whatever `cc` or `c++` resolves to on a laptop.
4. **Pin platform SDKs** with the same rigor as compilers: Windows SDK version, macOS SDK via a named Xcode version, Android NDK revision (its clang is bundled, do not substitute a system clang), and the oldest glibc you ship against — build release artifacts on that oldest baseline, glibc symbol versions only move forward.
5. **Keep a second compiler lane on the host** (`g++` plus `clang++`) so a suspected miscompile can be triangulated before filing anything upstream.
6. **Roll out upgrades one component at a time** in a dedicated branch: bump compiler only, or standard library only, or SDK only; a regression must be attributable to exactly one change.
7. **Triage regressions by class**: new warnings are code fixes or suppressed with a written reason; link or ABI breaks go to the compatibility owner → cpp-abi-and-binary-compatibility; a confirmed miscompile is reduced, pinned back, and reported (GCC Bugzilla, LLVM issues, Microsoft Developer Community).
8. **Enforce parity**: CI and the developer container resolve the same versions; verify with `g++ --version`, `clang++ --version`, `xcrun --show-sdk-version` output checked into or produced by the pipeline.

## Compatibility matrix
| Compiler | C++17 | C++20 usable | C++23 usable | Standard library shipped |
|---|---|---|---|---|
| GCC | 7 (9 for full) | 11 | 13 | libstdc++ (GLIBCXX) |
| Clang | 5 | 15 (ranges in libc++) | 17 | libc++ or libstdc++, chosen explicitly |
| Apple clang | 11 | 14 | 15 | libc++ only |
| MSVC | VS2017 15.7 | VS2022 17.3 | 17.11 | MSVC STL |

| Standard library | Hard reality to encode in policy |
|---|---|
| libstdc++ | dual ABI since GCC 5; `_GLIBCXX_USE_CXX11_ABI=0` only when linking legacy binaries; `_GLIBCXX_ASSERTIONS` is the cheap debug mode |
| libc++ | LLVM 19 replaced `_LIBCPP_DEBUG` with `_LIBCPP_HARDENING_MODE`; debug hardening is a per-binary choice |
| MSVC STL | binary-incompatible across major toolsets; `_ITERATOR_DEBUG_LEVEL` mismatch is a link or ODR error, not a warning |

## Toolchain declaration files
| Build setup | Where the toolchain is pinned |
|---|---|
| CMake | `CMakePresets.json` (exact `CMAKE_CXX_COMPILER`, `CMAKE_SYSTEM_VERSION`) plus a toolchain file for cross targets |
| Meson | machine file: `[binaries] cpp = '/usr/bin/clang++-17'`, passed with `--native-file` |
| conan | a committed profile naming compiler, version, and libcxx |
| vcpkg | pinned builtin triplet plus the compiler the CI image provides |
| container | image tag pinned by digest, not `latest` |

```jsonc
// CMakePresets.json (excerpt) — the file a fresh clone and CI both read
{ "version": 6, "configurePresets": [{
    "name": "dev", "generator": "Ninja",
    "cacheVariables": { "CMAKE_CXX_COMPILER": "/usr/bin/g++-13",
                        "CMAKE_CXX_STANDARD": "20" } } ] }
```

## Rollout policy
| Situation | Action |
|---|---|
| New distro or image bumps the default compiler | ignore it; the pinned path in the declaration file wins |
| Planned upgrade (e.g. GCC 13 → 14) | one PR, one component; old lane kept for two releases as rollback |
| New warnings after a bump | fix the code first; suppress only with a written reason → cpp-compiler-linker-usage |
| Suspected miscompile | reproduce on the second compiler lane; if it differs, reduce and report upstream, pin back meanwhile |
| Team member on a different OS | they use the pinned container or the pinned toolchain package, not the OS default |

## Rules
- Never let the compiler version come from whatever `cc` or `c++` resolves to on a developer machine; it is pinned in a file the build reads.
- Never mix libstdc++ and libc++ objects in one Linux binary, and never link MSVC objects built with different toolsets or `_ITERATOR_DEBUG_LEVEL` values.
- Never upgrade more than one toolchain component (compiler, standard library, SDK) in a single change; regressions must be attributable.
- Never build release artifacts against a newer glibc or SDK than the oldest platform you support.
- Never adopt a package-manager "latest" clang (Homebrew, apt metapackages) as the team toolchain; pin an exact version or image digest.
- Prefer keeping one older compiler lane installed and documented for bisecting suspected miscompiles.

## Done when
- One declaration file in the repository names every compiler, standard library, and SDK with exact versions, and the build reads it.
- A fresh clone on a clean machine (or the project container) configures and builds with zero manual toolchain steps.
- CI and the developer container print identical `--version` output for every pinned tool.
- The standard library choice is explicit and a mixed-standard-library link fails or is prevented by a check.
- A rollback note names the previous pinned versions and the exact command to select them.
