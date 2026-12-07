---
name: cpp-dependency-management
description: Use when finding, pinning, and integrating third-party C++ libraries. Covers Conan and vcpkg selection, FetchContent and vendoring policy, source pinning and licenses, SBOM triage for vendored code, interface targets. Not for building the library you ship (see cpp-libraries-and-packaging), pipeline caching (see cpp-ci-cd), build-system syntax (see cpp-cmake).
---

# C++ Dependency Management

## Scope
In: choosing one dependency mechanism per project, pinning exact upstream versions, integrating results as CMake imported targets, wrapping them in project-owned interface targets, license and SBOM triage for everything pulled in.
Out (see other skills): building and publishing the library you ship → cpp-libraries-and-packaging; caching dependencies in pipelines → cpp-ci-cd; CMake target and generator syntax → cpp-cmake; compiler and standard-library compatibility of a candidate → cpp-toolchain-management; artifact signing and byte-level provenance → cpp-reproducible-builds-and-supply-chain.

## Workflow
1. **Pick one mechanism** from the selection table below; one project uses exactly one primary mechanism, and FetchContent is the only sanctioned second mechanism (for small additions to a manager-based build). Never mix Conan and vcpkg in one project.
2. **Pin the version** to an immutable identifier before writing any integration code: a package revision for Conan, a baseline plus version override for vcpkg, a tag or full commit SHA for FetchContent. Branch names and floating versions are never acceptable.
3. **Integrate through imported targets.** The dependency must arrive as `Foo::Foo`; if upstream provides no CMake config, write a small imported-target shim rather than scattering `include_directories`/`link_libraries` calls.
4. **Wrap in a project interface target.** Every third-party library is consumed through `proj::thirdparty_foo` (an INTERFACE library that links the real target and carries shared usage requirements). This keeps manager swaps out of application sources.
5. **Triage licenses and record the SBOM** per the license table before the dependency is merged; a dependency without a recorded license and source URL does not land.
6. **Verify**: delete the build directory and dependency cache, rebuild from a clean clone, and confirm the build resolves the pinned versions (lockfile hash, baseline, or `GIT_TAG`) with no network fetch of unpinned refs.

## Mechanism selection
| Situation | Mechanism | Why |
|---|---|---|
| Application or library shipping to fixed desktop/server platforms, offline builds matter | vcpkg manifest mode | one `vcpkg.json`, binary caching, reproducible via baseline |
| Library or product consuming a curated registry, many shared internal packages | Conan 2.x | lockfiles, component model, private remotes for internal packages |
| One or two small libraries, no registry available, build-from-source acceptable | FetchContent | zero external tooling; pin is a git tag or SHA |
| Air-gapped build, audit demands source in-tree, or upstream has no release process | Vendoring | copy source into `third_party/`, record provenance per the vendoring table |

## Conan 2.x integration
Pin in `conanfile.txt` (or a `conanfile.py` when components or options are needed), resolve with a lockfile so transitive versions are frozen:
```text
# conanfile.txt
[requires]
fmt/11.0.2
spdlog/1.14.1
[generators]
CMakeDeps
CMakeToolchain
[layout]
cmake_layout
```
```sh
conan lock create .                 # commit conan.lock; bump deliberately
conan install . --build=missing
cmake --preset conan-default && cmake --build --preset conan-release
```
Prefer `--build=missing` over always building from source; pin revisions with `fmt/11.0.2#<recipe-revision>` only when a registry package was re-uploaded.

## vcpkg manifest mode
`vcpkg.json` pins the registry snapshot with `builtin-baseline` (a vcpkg commit); a version conflict is resolved with `overrides`, never by editing transitive requirements:
```json
{
  "name": "proj",
  "builtin-baseline": "c82dc0ce630b0f7ee3df9d094ab02c8cc0db2e29",
  "dependencies": [ "fmt", { "name": "spdlog", "version>=": "1.14.1" } ],
  "overrides": [ { "name": "fmt", "version": "11.0.2" } ]
}
```
Configure with `-DCMAKE_TOOLCHAIN_FILE=$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake`; bump deliberately with `vcpkg x-update-baseline` and commit the new baseline.

## FetchContent pinning
```cmake
include(FetchContent)
FetchContent_Declare(fmt
  GIT_REPOSITORY https://github.com/fmtlib/fmt.git
  GIT_TAG        11.0.2)              # tag or full SHA, never a branch
set(FMT_INSTALL OFF)                  # do not install third-party targets
FetchContent_MakeAvailable(fmt)
add_library(proj::fmt ALIAS fmt::fmt) # interface target per step 4
```
Set `FETCHCONTENT_FULLY_DISCONNECTED=ON` in CI after the first populate so a stale source tree is an error, not a silent re-download.

## Vendoring and license triage
Vendor only what the selection table forces; strip tests, docs, and examples from the copy and record every entry in `DEPENDENCIES` (name, version, exact source URL and commit, license, SPDX id, who added it).
| License class | Examples | Policy |
|---|---|---|
| Permissive | MIT, BSD-2/3, Apache-2.0, Boost-1.0 | accept; keep the license file in the vendored copy |
| Weak copyleft | LGPL-2.1/3.0, MPL-2.0 | accept only if linked dynamically or the license otherwise permits your distribution; note the linkage requirement |
| Strong copyleft | GPL-2.0/3.0, AGPL | reject for shipped code unless the whole product accepts the obligations; escalate, do not decide silently |
| Unknown or missing | — | block; upstream must clarify before intake |

## Rules
- Never depend on a branch, tag alias, or unpinned version; every pin is a lockfile entry, baseline plus override, or immutable commit identifier.
- Never mix Conan and vcpkg in one project; pick per the selection table and stay with it.
- Never let application sources link a raw upstream target name; they use the project interface target only.
- Never install or export third-party targets from your own package; consumers of your package get dependency metadata, not vendored targets → cpp-libraries-and-packaging.
- Never vendor more than builds: no tests, docs, or build systems of the vendored copy.
- Prefer the smallest dependency that satisfies the need; a 200-line header beats a framework when the need is 200 lines.

## Done when
- Exactly one primary mechanism is configured, its pin file (`conan.lock`, `vcpkg.json`, or `GIT_TAG` list) is committed, and no dependency resolves from a branch.
- Every third-party library is consumed through a `proj::` interface target; grep shows no raw upstream target names outside the integration file.
- `DEPENDENCIES` (or the manager's lockfile plus license metadata) lists name, version, source, and license for every dependency, including transitive ones for vendored code.
- A clean clone with an empty cache builds offline-capable (all refs pinned) and `ctest` passes against the pinned set.
