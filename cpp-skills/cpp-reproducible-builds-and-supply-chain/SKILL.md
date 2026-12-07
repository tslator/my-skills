---
name: cpp-reproducible-builds-and-supply-chain
description: Use when controlling build inputs and dependency provenance for C++ deliverables. Covers reproducible-build requirements and SOURCE_DATE_EPOCH, dependency provenance and lockfiles, SBOM generation, artifact signing and verification, compiler and toolchain pinning, mirror and cache integrity. Not for third-party intake policy (see cpp-dependency-management), release publishing steps (see cpp-release-and-deployment), pipeline layout (see cpp-ci-cd).
---

# Reproducible Builds and Supply Chain

## Scope
In: making C++ deliverables rebuildable and traceable — eliminating build nondeterminism, `SOURCE_DATE_EPOCH` and time normalization, hash-pinned dependencies and committed lockfiles, SBOM generation, artifact signing and verification, compiler and toolchain pinning, mirror and cache integrity, and signing of firmware update images.
Out (see other skills): choosing and licensing third-party code → cpp-dependency-management, publishing to registries and feeds → cpp-release-and-deployment, pipeline job layout and caching stages → cpp-ci-cd, selecting compiler and SDK versions → cpp-toolchain-management, build-system syntax → cpp-cmake, library packaging mechanics → cpp-libraries-and-packaging, signing-key custody and rotation → out of scope for this area.

## Workflow
1. **Pick the reproducibility tier**: *reproducible* (third parties can rebuild bit-for-bit) for shipped binaries and firmware images; *hermetic* (pinned inputs, identical hashes on one image) for internal artifacts. The tier decides whether steps 2–4 are release gates or best-effort.
2. **Inventory nondeterminism**: rebuild twice in different directories and diff the artifacts; classify every byte difference with the table below before touching the pipeline.
3. **Normalize time**: export `SOURCE_DATE_EPOCH` (Unix seconds of the release commit, never "now") in every build; compile with `-Wdate-time` to find and remove `__DATE__`/`__TIME__`; create archives deterministically (`ar rcSD`, or CMake's `CMAKE_AR` with the `D` modifier).
4. **Normalize paths and locale**: compile with `-ffile-prefix-map=$PWD=.` (plus `-debug-prefix-map` for existing debug info), set `LC_ALL=C`, and strip hostname, username, and absolute paths from generated files.
5. **Pin every input by hash**: each dependency manager gets a committed lockfile or baseline carrying content hashes (table below). A dependency resolved from a mutable tag or branch is not pinned.
6. **Pin the toolchain**: record the exact compiler version — container image digest or declared toolchain — in the build definition; version selection rationale belongs to cpp-toolchain-management, the pin itself lives here.
7. **Generate an SBOM per release** (CycloneDX or SPDX) from the *resolved* dependency graph, not from manifests, and store it beside the artifact.
8. **Sign and verify**: sign every shipped artifact and checksum file; the release notes carry the exact verification command. Verification runs in a clean environment holding only the published public key — never in the pipeline stage that produced the artifact.
9. **Protect caches and mirrors**: package mirrors are reachable only over pinned hosts with hash verification; ccache keys include the compiler version so a toolchain bump cannot resurrect stale objects.
10. **Verify**: two independent rebuilds (different paths, ideally different machines) produce identical SHA-256 for every artifact, and the published verification command exits 0 on a clean machine.

## Nondeterminism sources and fixes
| Source | Fix |
|---|---|
| `__DATE__`, `__TIME__`, build-date strings | `SOURCE_DATE_EPOCH`; `-Wdate-time` finds offenders |
| Absolute paths in debug info, `__FILE__`, asserts | `-ffile-prefix-map=$PWD=.` |
| Locale-dependent formatting in codegen | `LC_ALL=C` in every build recipe |
| Archive member order | `ar rcSD` / deterministic archives |
| Unordered-container iteration in generators | iterate sorted keys in code-generation tools |
| Compiler or linker version drift | pin image digest; rebuild after any bump → cpp-toolchain-management |
| Parallel-build races on generated files | serialize generation; one producer per output |

## Pinning by dependency manager
```cmake
# CMake FetchContent: hash-pinned archive, never a floating tag
FetchContent_Declare(fmt
  URL https://github.com/fmtlib/fmt/archive/refs/tags/11.0.2.tar.gz
  URL_HASH SHA256=<exact-hash>)
```
```sh
# Conan: commit the lockfile; CI installs only from it
conan lock create --reference=pkg/1.2.0 --lockfile-out=conan.lock
conan install --lockfile=conan.lock --build=missing
# vcpkg: commit vcpkg.json plus the builtin-baseline git SHA in vcpkg-configuration.json
```
Intake rules for new dependencies belong to cpp-dependency-management; here every resolved version must carry a hash that CI re-checks.

## SBOM and signing commands
```sh
syft dir:build -o cyclonedx-json > sbom.cdx.json   # or conan lock export / cdxgen
sha256sum app firmware.bin > SHA256SUMS
cosign sign-blob --key cosign.key --output-signature app.sig app
cosign verify-blob --key cosign.pub --signature app.sig app && sha256sum -c SHA256SUMS
```

## Rules
- Never ship an artifact whose inputs are not recorded: lockfile, toolchain digest, and `SOURCE_DATE_EPOCH` accompany every release.
- Never pin by mutable tag or branch; only commit SHAs and content hashes.
- Never treat a cache as provenance: ccache accelerates builds, lockfiles define inputs.
- Never verify in the build pipeline; verification runs on a clean machine with only the published key.
- Prefer detached signatures plus a checksum file over hashes embedded in release-notes prose.
- Never place signing keys in the repository or plain CI variables; key custody is out of scope for this area but the absence of plaintext custody is checked here.

## Done when
- Two rebuilds from a fresh clone in different directories produce byte-identical artifacts (matching SHA-256) for the chosen tier.
- Every third-party input appears in a committed lockfile or baseline with a hash, and CI fails any download lacking one.
- The release directory contains artifact, `SHA256SUMS`, signature, and SBOM, and the documented verification command exits 0 on a clean machine.
- `-Wdate-time` is warning-free, and `-ffile-prefix-map` plus `SOURCE_DATE_EPOCH` appear in the release build configuration.
- The build definition names the toolchain by exact version or image digest.
