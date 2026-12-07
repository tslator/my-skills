---
name: cpp-ci-cd
description: Use when automating C++ builds, tests, analysis, and releases in pipelines. Covers compiler and platform matrices, ccache and caching, out-of-source builds, sanitizer and coverage stages, artifact handling, release automation, failure triage. Not for configuring the quality tools themselves (see cpp-formatting-and-static-analysis), packaging mechanics (see cpp-libraries-and-packaging), reproducible-build controls (see cpp-reproducible-builds-and-supply-chain).
---

# C++ CI/CD

## Scope
In: pipeline layout for C++ repositories, compiler and platform matrix design, ccache and dependency caching, one build directory per configuration, sanitizer and coverage as dedicated stages, artifact handling, release automation on tags, and a failure-triage playbook.
Out (see other skills): configuring clang-tidy/clang-format/compiler-warning policy → cpp-formatting-and-static-analysis; sanitizer flag semantics and report interpretation → cpp-sanitizers-and-dynamic-analysis; coverage tool setup and thresholds → cpp-code-coverage; package build mechanics → cpp-libraries-and-packaging; publishing and changelogs → cpp-release-and-deployment; SOURCE_DATE_EPOCH and provenance → cpp-reproducible-builds-and-supply-chain; cross-target sysroots → cpp-cross-compilation.

## Workflow
1. **Stand up the minimal green pipeline first**: configure, build, and run tests on one pinned runner and compiler; only then widen. A matrix on a red baseline multiplies noise.
2. **Design the matrix** from the axes table; every axis value is an exact pinned version, exclusions are listed explicitly, and `fail-fast: false` so one cell failure does not hide the others.
3. **Add ccache** keyed on OS + compiler + build type, with the compiler launcher set in the CMake configure step; cache only compiler objects, never build directories.
4. **Add dependency caching** matching the manager: `~/.conan2` for Conan, vcpkg binary caching directory for vcpkg; include the lockfile/baseline hash in the cache key so a deliberate bump misses the cache.
5. **Split special builds into dedicated jobs**: sanitizers and coverage get their own build directories and jobs; they never share a directory or binary with the test build.
6. **Publish artifacts per job**: JUnit test results, coverage report, binaries plus debug symbols, named with commit SHA and matrix cell; set retention on everything bulky.
7. **Automate releases on tag push** only: build `RelWithDebInfo`, attach artifacts to the release, and record toolchain versions in the artifact metadata.
8. **Verify**: a no-op push shows high ccache hit rates, every job posts a machine-readable result, and the tag pipeline produces downloadable versioned artifacts.

## Matrix design
| Axis | Values | Rule |
|---|---|---|
| OS | `ubuntu-24.04` always; `windows-2022`/`macos-14` only if the product ships there | pin the image, not `*-latest`, for release pipelines |
| Compiler | two GCC and one Clang majors (e.g. gcc-12, gcc-13, clang-18) | pin exact versions via apt/LLVM repos; newest is the default, oldest is the support floor |
| Build type | `Debug` for tests | sanitizers and coverage need debug info; `Release` builds run only in the release pipeline |
| Standard | only if the project supports more than one | one cell per supported standard, otherwise omit the axis |
Keep the matrix ≤ 8 cells for PRs; full matrix on main and tags. Cross-compile targets are separate jobs → cpp-cross-compilation.
```yaml
strategy:
  fail-fast: false
  matrix:
    include:
      - { os: ubuntu-24.04, cc: gcc-12, cxx: g++-12, type: Debug }
      - { os: ubuntu-24.04, cc: gcc-13, cxx: g++-13, type: Debug }
      - { os: ubuntu-24.04, cc: clang-18, cxx: clang++-18, type: Debug }
      - { os: windows-2022, cc: cl, cxx: cl, type: Debug }
```

## Caching
```yaml
- uses: hendrikmuhs/ccache-action@v1.2
  with:
    key: ${{ matrix.os }}-${{ matrix.cxx }}-${{ matrix.type }}
- name: Configure
  run: >
    cmake -S . -B build-${{ matrix.cxx }}-${{ matrix.type }}
    -DCMAKE_BUILD_TYPE=${{ matrix.type }}
    -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
```
One build directory per matrix cell and per special configuration (`build-asan/`, `build-cov/`); a shared directory across cells silently mixes objects. Conan cache key includes the `conan.lock` hash; vcpkg uses `VCPKG_BINARY_SOURCES=clear;x-gha,readwrite` with the baseline in the key.

## Stage layout
| Stage | Trigger | Build config | Contents |
|---|---|---|---|
| build + test | every PR | `Debug`, ccache | `cmake --build`, `ctest --output-junit results.xml` |
| sanitizers | PR touching code | `Debug` + ASan/UBSan; TSan in its own job | TSan never shares a build with ASan (incompatible) → cpp-sanitizers-and-dynamic-analysis |
| coverage | main + PR | `Debug` with `--coverage` | gcovr/llvm-cov report artifact → cpp-code-coverage |
| static analysis | PR | configure-only + `compile_commands.json` | clang-tidy diff mode → cpp-formatting-and-static-analysis |
| release | tag `v*` | `RelWithDebInfo` | package → cpp-libraries-and-packaging, publish → cpp-release-and-deployment |

## Artifacts and release automation
Upload per job with `actions/upload-artifact@v4`: test XML always; binaries with debug symbols and a `BUILDINFO.txt` (commit SHA, runner image, compiler version, cache key) from release jobs. Never upload caches or build directories. Release jobs run on tags only, build once, and attach every platform artifact to the same release so a consumer can pair binary with symbol file.

## Failure triage
| Symptom | First checks |
|---|---|
| Green locally, red in CI | compiler version drift (was the CI version pinned?), stale cache (bump the key and rerun), path/line-ending assumptions |
| Fails in exactly one matrix cell | compiler-bug list for that version, then isolate with a minimal flag reduction; do not paper over with exclusions without a note |
| Flaky pass/fail | rerun the job 5×, then the TSan job; suspect timing and shared state → cpp-concurrency-and-coroutines |
| Sudden timeout or runner OOM | ccache hit-rate collapse, matrix growth, a test that allocates unboundedly |
| Works on PR, fails on main | merge-order interaction or a cache keyed too loosely to see the dependency bump |

## Rules
- Never cache build directories or share one build directory across matrix cells or configurations; cache compiler objects and dependency stores only.
- Never run sanitizer, coverage, and release builds from the same configuration or artifacts; each stage rebuilds in its own directory.
- Never use floating runner images or unpinned compilers in the release pipeline; PR pipelines may use pinned LTS images at minimum.
- Never enable TSan in a job that enables ASan; they are separate jobs with separate caches.
- Prefer `fail-fast: false` and JUnit test output so a failed cell still reports the rest.
- Never let the release pipeline rebuild from a different configuration than was tested; promote tested artifacts or rebuild with recorded inputs → cpp-reproducible-builds-and-supply-chain.
- Never gate merges on non-required informational jobs; mark triage-only jobs non-blocking.

## Done when
- A push to a branch runs the full documented matrix green, and the required checks blocking merge are named in branch protection.
- A no-op push reports ccache hit rate above 80% (`ccache -s` in the job log), and every dependency bump provably misses the cache via its key.
- Sanitizer and coverage jobs exist as separate configurations and upload distinct report artifacts; TSan runs alone.
- Pushing a `v*` tag produces versioned artifacts for every shipping platform, each carrying commit SHA and toolchain versions.
- The pipeline file documents every matrix axis, exclusion, and cache key in comments a newcomer can verify against the README.
