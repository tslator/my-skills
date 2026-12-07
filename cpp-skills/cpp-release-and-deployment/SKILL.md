---
name: cpp-release-and-deployment
description: Use when versioning and publishing C++ applications and libraries. Covers semantic versioning and soversion, release notes and changelogs, package feeds and registries, installation layouts and prefixes, update and rollback procedures, deprecation policy communication. Not for package build mechanics (see cpp-libraries-and-packaging), artifact integrity controls (see cpp-reproducible-builds-and-supply-chain), pipeline automation (see cpp-ci-cd).
---

# Release and Deployment

## Scope
In: version numbering and soversion policy, release notes and changelogs, publishing to package feeds and registries, install layouts and prefixes, update and rollback procedures, and communicating deprecation policy.
Out (see other skills): building the package itself → cpp-libraries-and-packaging; artifact signing, SBOM, and provenance → cpp-reproducible-builds-and-supply-chain; pipeline automation → cpp-ci-cd; ABI evolution rules and symbol-checker internals → cpp-abi-and-binary-compatibility; CMake install and export syntax → cpp-cmake.

## Workflow
1. **Classify the artifact**: application, shared library, or static/header-only library. soversion applies only to shared libraries; applications version freely; static libraries carry a version for metadata only.
2. **Fix the version source**: exactly one place defines the version (e.g., CMake `project(foo VERSION x.y.z)`); headers, package manifests, and binary metadata are generated from it. Never maintain two version strings.
3. **Apply semver to the public API**: breaking source or ABI change → major; additive → minor; fixes only → patch. When unsure whether a change breaks the ABI, run the ABI checker and let its verdict decide the bump → cpp-abi-and-binary-compatibility owns the tooling.
4. **Set the soversion rule**: soversion tracks the ABI, not the release. Bump it only when the ABI checker reports an incompatible interface; for C++ libraries ship `libfoo.so.<major>`, because C++ ABI rarely survives even a minor bump.
5. **Cut the release**: tag `vX.Y.Z`, generate the changelog from merged changes since the last tag under Added / Changed / Deprecated / Removed / Fixed; hand-write the breaking-change section — it is the part users actually read.
6. **Publish to the feeds** chosen in the table below. A published version is immutable: a broken release gets a new patch number, never an overwrite.
7. **Install to the standard layout** (below): `GNUInstallDirs` relative paths only, never hardcoded `/usr/local`; support `DESTDIR` so packagers can stage into image roots.
8. **Prove rollback**: keep the last two minor versions in the feed, co-installable by SONAME; after removing N and reinstalling N-1, dependent binaries must still start.
9. **Communicate deprecations** per the policy table before removing anything; mark code with `[[deprecated("use bar")]]` so the compiler repeats the changelog.
10. **Verify**: install into a clean container at a non-default prefix, `ldd` resolves every dependency, and the registry query or `pkg-config --modversion` equals the tag.

## Version and soversion policy
| Artifact | Release version | soversion | Rule |
|---|---|---|---|
| shared library | semver `x.y.z` | `x` (the major) | bump soversion only on an ABI-incompatible change; assume every major breaks it |
| static library | semver | none | consumers recompile, so source compatibility is the only bar |
| application | semver or date-based | none | pick one scheme and never mix schemes across releases |
| header-only library | semver | none | no binary artifact; the changelog is the whole contract |
| plugin `.so` against a host | semver | none | the interface ID, not the version, gates loading; reject mismatched builds at startup |

## Install layout and prefixes
```cmake
include(GNUInstallDirs)
install(TARGETS foo EXPORT fooTargets
        RUNTIME        DESTINATION ${CMAKE_INSTALL_BINDIR}
        LIBRARY        DESTINATION ${CMAKE_INSTALL_LIBDIR}
        ARCHIVE        DESTINATION ${CMAKE_INSTALL_LIBDIR}
        PUBLIC_HEADER  DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/foo)
```
| Deploy target | Prefix convention | Note |
|---|---|---|
| distro package | `/usr` | packager stages with `DESTDIR`; never build into `/usr/local` |
| site install | `/usr/local` | default of a plain `cmake --install` |
| self-contained app | `$ORIGIN`-relative rpath | ship private libs in a subdir; strip build rpaths at install |
| Conan or vcpkg consumer | the manager's storage | layout is the manager's choice; never assume FHS paths |

## Feeds, rollback, and deprecation
| Feed | Use it when | Rollback mechanism |
|---|---|---|
| Conan Center or a private Conan remote | consumers use Conan | keep prior recipe+package revisions in the remote |
| vcpkg registry (git) | consumers use vcpkg | baseline points at an older commit; never rewrite history |
| apt or rpm repository | OS packaging | keep N-1 in the repo; `apt install foo=1.2.3-1` |
| tarball on a release page | everything else | prior releases stay downloadable forever |
| Deprecation event | Announce at | Earliest removal |
| API marked `[[deprecated]]` plus a changelog entry | release N | major N+2 for libraries, major N+1 for applications |
| runtime option default flipped | release N | minor N+1 |
| soversion bump (ABI break) | the breaking release notes | immediate — the major bump is the announcement |

## Rules
- Never publish a version number twice; a bad release gets a new patch number, never an overwrite.
- Never let release version and soversion drift silently; record the ABI checker verdict in the release notes.
- Never hardcode an absolute install path; every path is relative to the prefix via `GNUInstallDirs`.
- Never cut a release without notes; if the diff is empty, the release does not exist.
- Never remove a deprecated API outside its policy window, and never remove one without a `Removed` entry naming the replacement.
- Prefer machine-generated Added and Fixed sections plus hand-written breaking-change prose.
- Never delete a superseded package revision from a feed, even minutes after upload.
- Never bump a major version on a patch-only diff; if the ABI checker forces a major, the diff was not patch-only.

## Done when
- Tag `vX.Y.Z` exists and the changelog names every breaking change with its replacement.
- The version string lives in exactly one source file and every generated copy matches the tag.
- A clean container installs the package at a non-default prefix, `ldd` resolves every shipped binary, and the registry query equals the tag.
- Rollback demonstrated: install N, remove it, reinstall N-1, and a dependent binary still runs.
- Every `[[deprecated]]` symbol in this release has a changelog entry and a named removal version.
