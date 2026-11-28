---
name: c-dependency-management
description: Use when finding, pinning, vendoring, or auditing third-party C libraries. Covers pkg-config discovery, Conan and vcpkg, Meson subprojects, vendoring policy, source pinning and licenses, CVE and SBOM triage for vendored code. Not for building the library you ship (see c-libraries-and-packaging), pipeline caching (see c-ci-cd), autotools macros (see c-autotools-legacy).
---

# Dependency Management

## Scope
In: choosing, locating, pinning, vendoring, and auditing third-party C code.
Out (see other skills): building and exporting your own library → c-libraries-and-packaging,
pipeline caching of dependencies → c-ci-cd, autotools probe macros → c-autotools-legacy,
build-system choice → c-build-system-selection, crypto algorithm choice → c-crypto-usage.

## Workflow
1. **Ask whether the dependency is needed at all.** For a 20-line helper (a ring buffer, a
   base64 decoder) write it and test it; a dependency is a permanent maintenance liability
   with a build-time cost on every platform you support.
2. **Prefer what the target already has.** System libraries found through `pkg-config` cost
   nothing to build and inherit the distro's security maintenance. Check before fetching:
   `pkg-config --list-all | grep -i <name>`, `pkg-config --exists uuid && echo yes`.
3. **Pick the acquisition mechanism from the build system** (table below) — do not run two
   mechanisms in one project.
4. **Pin by commit hash or release archive plus checksum**, never by a floating branch.
   Record upstream URL, version or hash, license, and SPDX id in one manifest file.
5. **Audit on entry, not later**: license compatibility, whether it drags in its own
   dependency tree, whether it builds with your warning flags, and who maintains it (last
   release date, open security issues).
6. **Verify** the pin is real: a fresh clone with no network access must build
   (`git submodule update --init` offline, or the archive cache present), and the build must
   not silently fall back to a system copy of a different version.

## Acquisition mechanism
| Situation | Mechanism | Pin form |
|---|---|---|
| Library is in the distro image you target | system + `pkg-config` | distro package version in the CI image |
| Meson project | subproject + `.wrap` file | `revision=` commit hash + `hash=` SHA-512 |
| CMake project, cross-platform binaries | Conan (`CMakeToolchain`, `CMakeDeps`) | `conan.lock` |
| CMake project, Windows-first or Visual Studio | vcpkg manifest mode | `vcpkg.json` + `builtin-baseline` |
| One small single-file library (stb-style) | vendored source in `third_party/` | commit hash in the file header + `UPSTREAM.md` |
| Embedded SDK or vendor HAL | vendored tree, never fetched | tag or hash recorded in `UPSTREAM.md` |

## Vendoring rules that survive an audit
```text
third_party/
  cjson/            # upstream sources, unmodified whenever possible
    UPSTREAM.md     # URL, tag or hash, license, SPDX, why it is here, local patches list
    patches/        # every local change as a .patch, applied at build time or documented
```
- Copy sources verbatim and add `-isystem` for their include path so their warnings do not
  pollute your `-Werror` build: `-isystem third_party/cjson/include`.
- Never edit vendored sources in place. If you must, keep the patch file and list it in
  `UPSTREAM.md`; an unpatched tree can be updated in one commit, a hand-edited tree cannot.
- Build only the files you use. A vendored library compiled as one extra object per upstream
  file makes every upstream update a rebuild of everything.
- One copy rule: if two dependencies need different versions of the same library, that is a
  design decision, not a build error to defeat. Static-link one into the consumer with hidden
  visibility, or drop one dependency.

## pkg-config discovery pattern
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(UUID REQUIRED IMPORTED_TARGET uuid>=2.37)
target_link_libraries(app PRIVATE PkgConfig::UUID)
```
Meson does this natively: `dependency('uuid', version: '>=2.37')`. In both cases require a
version — an unversioned `dependency('foo')` accepts whatever ancient release the CI image
ships, and the build breaks only on a developer machine.

## CVE and SBOM triage for vendored code
- Generate an SBOM so triage is possible at all: `cdxgen`, `syft dir:. -o spdx-json`, or the
  CycloneDX generator your build system supports. Commit it with the release, not only in CI.
- Subscribe to the upstream security list or watch the release notes of anything vendored;
  vendored code gets no distro security updates, so the triage duty is yours.
- Triage order for a report: is the vulnerable function reachable from your call sites?
  Grep for the symbol (`nm -C --undefined-only` on your objects, or grep the call sites).
  Unreachable → record the assessment and update on the next regular bump. Reachable →
  update, or apply the upstream patch as a listed patch file.
- Never claim "not affected" without writing down why. The note belongs in `UPSTREAM.md` or
  the advisory response, with a date.

## Rules
- Never depend on a floating branch, a tarball without a checksum, or a URL you do not
  control (a personal fork is a fork, not an upstream).
- Never accept a dependency whose license you cannot name. GPL under a static link is a
  distribution decision for a human, not an agent.
- Never let a dependency's headers leak into your public headers; wrap it behind your own
  interface or the version pin becomes part of your API.
- Never mix acquisition mechanisms (submodules plus Conan plus system packages) in one tree.
- Never vendor more of a library than you use when the upstream supports selective builds.
- Never update a pin and your own code in the same commit; the update must be revertable.

## Done when
- Every third-party tree has `UPSTREAM.md` with URL, exact pin, license, SPDX id, and local
  patches.
- A clean clone with no network access builds successfully, and `pkg-config` or the lockfile
  reports the expected versions (`pkg-config --modversion`, `conan graph info`, `meson
  subprojects info`).
- Dependency headers are reached with `-isystem` (or an `IMPORTED`/system target), so no
  third-party warning appears in your build log.
- An SBOM exists for the current build, and every open advisory against a vendored component
  has a written reachability assessment.
