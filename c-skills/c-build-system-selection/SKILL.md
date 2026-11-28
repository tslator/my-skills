---
name: c-build-system-selection
description: Use when choosing a build system for a new C project or migrating an existing one. Covers Make, CMake, Meson with Ninja, and autotools decision rules, ecosystem expectations for published libraries, CI fit, and when a hand-written Makefile is the right answer. Not for writing the build itself (see c-make-builds, c-cmake, c-meson-ninja, c-autotools-legacy).
---

# Build System Selection

## Scope
In: picking a build system for a new C project; deciding whether to migrate an existing one; weighing consumer ecosystem expectations, cross-compilation needs, build speed, CI simplicity, and team familiarity.
Out (see other skills): writing the build itself → c-make-builds, c-cmake, c-meson-ninja, c-autotools-legacy; directory layout and baseline config → c-project-setup; third-party discovery and vendoring → c-dependency-management; pipeline design → c-ci-cd; library install and packaging mechanics → c-libraries-and-packaging; kernel module builds → c-kernel-build-and-configuration; firmware project setup → c-embedded-project-setup; full bootstrap → c-new-project.

## Workflow
1. **Classify the project shape**: published library, small tool, hosted application with dependencies, firmware, or kernel module. Kernel modules have no choice — Kbuild is the interface (see c-kernel-build-and-configuration).
2. **Check ecosystem obligations before any preference.** The consumers' tooling decides:
   - Consumers will call `find_package()` or consume via vcpkg → CMake.
   - Distro and freedesktop consumers expect `pkg-config` files and a `configure --prefix` install flow → Meson or autotools.
   - Windows or MSVC consumers → CMake, which has the best generator and IDE support (see c-windows-msvc-portability).
3. **Apply the decision table** below; when two rows fit, the higher row wins.
4. **Tie-break** in order: team familiarity, CI simplicity (one configure + one build + one test command), build speed. An unfamiliar system costs more than a marginally better one.
5. **Migration**: only on a named pain point, and wrap rather than rewrite (see Migration rule).
6. **Hand off**: apply the owning skill — c-make-builds, c-cmake, c-meson-ninja, or c-autotools-legacy — to write the build; record the choice and its deciding reason in the README.
7. **Verify**: a fresh clone configures, builds, and tests with the documented commands on Linux plus every other target platform.

## Decision table
| Project shape | Recommended system | Why |
|---|---|---|
| Library published for strangers (distros, foreign build systems consume it) | CMake | de facto standard; `find_package` config packages plus pkg-config interop; MSVC support |
| Hosted library or app in the Linux/freedesktop ecosystem | Meson + Ninja | fast, sane defaults, first-class pkg-config and cross-build support |
| Small tool, roughly ≤ 20 sources, one platform, no configure-time probes | hand-written Make | zero dependencies; every C programmer can read and fix it |
| Medium project with options, tests, a handful of dependencies | Meson + Ninja or CMake | both fit; pick the one the team already knows |
| Heavy cross-compilation (Yocto, Android, many targets) | CMake or Meson | toolchain files and machine files are first-class (see c-cross-compilation) |
| Existing autotools tree you consume or maintain | keep autotools | probes and libtool already encode decades of portability fixes |
| Linux kernel module | Kbuild (no choice) | the kernel build system is the interface (see c-kernel-build-and-configuration) |
| MCU firmware | vendor SDK makefile or Meson cross build | board and toolchain support decide (see c-embedded-project-setup) |

Criteria behind the table, in order: consumer ecosystem expectations, cross-compilation support, build speed and developer ergonomics, CI simplicity, team familiarity.

## Ecosystem expectations
- **Published library**: consumers must find you without reading your docs — a pkg-config `.pc` file, a CMake Config package, or both. Authoring those files is owned by c-libraries-and-packaging and c-cmake; the selection decision is which discovery mechanism your audience uses, then pick the system that produces it cheapest.
- **CI fit**: every candidate must reduce to configure → build → test one-liners. Ninja and parallel make both saturate CI cores; autotools bootstrap (`autoreconf -fi`) adds a step and a toolchain-version hazard to every clean checkout. ccache works with all four.
- **Cross-compilation**: CMake toolchain files and Meson machine files are declarative and shareable; autotools `--host=triplet` works but probes misbehave without careful setup; hand-written Make needs every tool variable overridden by hand.

## Anti-patterns
- **Autotools for a new project.** Bootstrap complexity, generated-file noise, and libtool pain buy nothing a new project needs; autotools is for joining an ecosystem that already has it, not for starting one.
- **CMake for a 3-file tool.** A 60-line `CMakeLists.txt` plus generator indirection where one Makefile belongs; the tool gains nothing and every contributor pays the CMake tax.
- **Two build systems over the same targets.** A CMake tree and a hand-written Makefile both compiling the library will drift; pick one owner, expose the other only as a thin wrapper.
- **Rewriting a working build as a side effect of a feature change.** The rewrite buries the real change and discards portability fixes hidden in old probes.
- **Choosing by fashion over fit.** Meson is not automatically better than CMake for a project whose consumers all call `find_package()`.

## Migration rule
Wrap, do not rewrite. When a working autotools or Make build must gain a modern interface:
1. Keep the existing build as the single source of truth for compilation.
2. Add only the thin layer consumers are missing — generate the pkg-config file from the existing build, or add a CMake wrapper that invokes `configure` and `make` — instead of porting targets.
3. Port only when a named pain point survives the wrapper; keep the old build until the new one proves parity on platforms, options, and installed artifacts.
4. Delete the old build only after one full release cycle on the new one.

## Rules
- Never select autotools for a project that lacks both an existing autotools build and an ecosystem that requires it.
- Never select CMake for a project under ~20 sources with no dependencies, no install surface, and no cross-compilation need; use a hand-written Makefile.
- Consumer ecosystem expectations outrank team preference and build speed: a published library must speak its consumers' discovery mechanism (`find_package` or pkg-config).
- Never run two build systems over the same targets except as an explicit thin wrapper during a migration.
- Never migrate a working build without a named pain point, and never delete the old build before parity is proven.
- One build system per project; record the choice and its reason in the README so the next contributor does not relitigate it.

## Done when
- Exactly one build system is named, with the deciding criterion (consumer ecosystem, cross-compilation, speed, or team familiarity) written in the README.
- The handoff skill (c-make-builds, c-cmake, c-meson-ninja, or c-autotools-legacy) is identified for build authoring.
- A fresh clone builds and tests with the documented commands on every target platform, or each gap is recorded as a known issue.
- For migrations: the old build still works, the wrapper or ported build is proven at parity, and the deletion criterion is recorded.
