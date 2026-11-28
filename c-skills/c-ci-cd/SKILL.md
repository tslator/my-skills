---
name: c-ci-cd
description: Use when automating C project pipelines. Covers GitHub Actions layout as the default, matrix builds across compilers and standards, caching ccache and dependencies, running sanitizers and analyzers as gates, artifact and release automation, secrets in pipelines. Not for configuring the quality tools themselves (see c-static-analysis), coverage thresholds (see c-code-coverage), release policy content (see c-release-and-versioning).
---

# CI/CD for C Projects

## Scope
In: the pipeline shape — jobs, matrix, caching, gates, artifacts, release automation.
Out (see other skills): analyzer and linter configuration → c-static-analysis, coverage
measurement and thresholds → c-code-coverage, sanitizer flag matrices →
c-sanitizers-and-runtime-checks, release policy and ABI reports → c-release-and-versioning,
compiler flag policy → c-compiler-linker-usage.

## Workflow
1. **The pipeline runs exactly what a developer runs.** If the local build is
   `meson setup builddir && meson test -C builddir`, the CI job invokes those commands;
   divergent CI build scripts hide breakage until release.
2. **Order jobs by cost**: format and lint (seconds) → build plus unit tests per matrix
   entry → sanitizers → analyzers → cross builds → packaging. Spend minutes only on changes
   that got that far.
3. **Make the matrix express the support policy**, not curiosity: compilers × C standards you
   actually promise, plus one debug and one release configuration.
4. **Cache by content hash** (dependency lockfile, wrap revision) and never share a build
   directory or compiler cache across matrix entries.
5. **Gate on findings, not on warning counts.** Each gate is one job with one failure message
   and one documented escape hatch.
6. **Verify the pipeline**: break something on a throwaway branch and confirm the intended job
   fails; confirm a clean branch is green in about ten minutes.

## Reference layout (GitHub Actions)
```yaml
# .github/workflows/ci.yml
on:
  push: { branches: [main] }
  pull_request:
jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        include:
          - { cc: gcc,   std: c17, mode: debug }
          - { cc: clang, std: c17, mode: debug }
          - { cc: gcc,   std: c11, mode: release }
    steps:
      - uses: actions/checkout@v4
      - uses: hendrikmuhs/ccache-action@v1
        with: { key: ${{ matrix.cc }}-${{ matrix.std }} }
      - run: cmake -S . -B build -DCMAKE_C_COMPILER=${{ matrix.cc }}
                   -DCMAKE_C_FLAGS="-std=${{ matrix.std }} -Werror"
      - run: cmake --build build --parallel
      - run: ctest --test-dir build --output-on-failure
  sanitize:
    needs: build                       # flags from c-sanitizers-and-runtime-checks
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: cmake -S . -B build -DCMAKE_C_COMPILER=clang -DCMAKE_BUILD_TYPE=Sanitizer
      - run: cmake --build build && ctest --test-dir build --output-on-failure
```
One workflow file per trigger kind: `ci.yml`, `release.yml`, `nightly.yml`. Slow jobs
(full sanitizer matrix, fuzz seeds, cross builds, coverage upload) belong in nightly.

## Matrix design
| Axis | Values | Rule |
|---|---|---|
| Compiler | gcc, clang, (msvc) | oldest supported plus newest, not just latest |
| Standard | c11, c17, (c23) | the standards you ship against; one entry each |
| Build type | debug, release | release must run tests too — `-O2` finds different bugs |
| Sanitizer | asan+ubsan, tsan | separate job: sanitizers never share a build directory |
| Platform | linux, windows, macos | only where the code claims to work |
| Cross target | one representative (aarch64) | build-only unless you have an emulator runner |

## Caching
- `ccache` keyed per compiler and standard; check the hit rate in the log quarterly — a
  silently broken cache just looks like a slow pipeline.
- Cache dependency downloads by manifest hash: `hashFiles('conan.lock')`,
  `hashFiles('subprojects/*.wrap')`, or vcpkg binary caching. Never cache generated code
  keyed on a branch name; key on the generator's content hash.
- Print tool versions (`cc --version`, `cmake --version`) in a setup step so a runner image
  change is diagnosable from the log.

## Gates worth enforcing
1. Format and lint check (`clang-format --dry-run -Werror`, `clang-tidy` on changed files).
2. Build with `-Werror` on every matrix entry.
3. Unit tests per entry, plus one sanitizer run over the same suite.
4. Static analysis on changed files, with a committed baseline for legacy noise.
5. Docs build with warnings as errors, if the project has docs.
6. Packaging smoke test: install the artifact into a clean container and link a trivial
   consumer against it — packaging failures are invisible until someone else installs.

## Artifacts and release automation
- Upload artifacts per job named with target and hash; keep them for the support window.
- Release jobs run only on tags: build the source bundle plus binaries, checksum, attach to
  the release. Never build release binaries from a branch-triggered workflow.
- Sign what you publish (checksums at minimum, `cosign` or `gpg` where the ecosystem expects
  it) and publish the checksums beside the artifacts.
- Secrets come from the secrets store, never an echoed environment variable; prefer
  environment-scoped deploy keys or OIDC role assumption over long-lived tokens.

## Rules
- Never `continue-on-error` a job meant to be a gate; make it non-required instead and say
  which.
- Never disable a test to make CI green; fix it or mark it skipped with a linked issue.
- Never publish from a non-tag trigger, and never build release artifacts from untrusted
  checkout context (`pull_request_target` with a PR checkout).
- Never cache build trees across matrix entries; cache only downloads and compiler caches.
- Never put a secret in a container layer or a build log.
- Every flaky test gets a bug and a re-run limit; a permanently retried job is a hidden
  disabled test.

## Done when
- A pull request runs the full matrix and is green or has exactly one named failing job.
- The pipeline invokes the documented local commands, and logs print tool versions and cache
  hit rates.
- Sanitizer, static-analysis, and packaging gates each fail a deliberately broken branch.
- Tag pushes produce downloadable, checksummed artifacts with no manual step.
