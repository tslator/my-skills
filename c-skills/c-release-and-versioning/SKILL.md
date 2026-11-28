---
name: c-release-and-versioning
description: Use when cutting releases of a C library or tool. Covers semantic versioning and ABI compatibility policy, soname updates, ABI diff reports with abidiff, changelog and deprecation flow, reproducible builds and source bundles, distribution channels, supporting old versions. Not for symbol visibility mechanics (see c-libraries-and-packaging), pipeline automation (see c-ci-cd), bootloader image formats (see c-bootloaders-and-firmware-update).
---

# Release and Versioning

## Scope
In: the version number and soname a change earns, the ABI gate that proves it, deprecation and removal policy, changelog and tags, reproducible source bundles, distribution channels, the support matrix for old releases.
Out (see other skills): symbol visibility and export mechanics → c-libraries-and-packaging, pipeline YAML and job layout → c-ci-cd, bootloader image formats and A/B update schemes → c-bootloaders-and-firmware-update, interface design policy → c-api-design, doc and man page tooling → c-documentation.

## Workflow
The release is a gate: each step blocks the next, and a step that fails stops the release rather than being noted.
1. **Classify against the ABI, not the changelog**: MAJOR = a source or ABI break, MINOR = additive and ABI-compatible, PATCH = behaviour fixes at the same ABI. A "tiny" change that moves a struct field is a MAJOR.
2. **Set release version and soname independently** — `2.4.1` and libtool `current:revision:age` (or CMake `VERSION`/`SOVERSION`) track different facts.
3. **Run the ABI gate** against the reference dump of the last release; an incompatible diff is suppressed, reverted, or promoted to a MAJOR before anything else happens.
4. **Cut the changelog** from `changelog.d/` fragments — a release is a concatenation, never archaeology — with a migration line for every break.
5. **Tag a clean tree**: the tag commit is the tested commit, never a branch tip.
6. **Require CI green on the tag commit**, with sanitizer and ABI jobs clean (see c-sanitizers-and-runtime-checks).
7. **Regenerate docs and man pages from the tag** (see c-documentation); update version strings and `LIBFOO_VERSION_*` macros until every source agrees.
8. **Build reproducibly from the tag**, write `sha256sums.txt`, sign the artifacts and the annotated tag.
9. **Publish, then smoke-test**: a clean container installs the published artifact and builds and runs a consumer against it.
10. **Verify**: `readelf -d` shows the intended soname, and a consumer built against the previous release still runs against the new one.

## Version numbers and soname
| Bump | Meaning | soname |
|---|---|---|
| MAJOR | source or ABI break | changes: `libfoo.so.2` → `libfoo.so.3` |
| MINOR | additive, ABI-compatible | unchanged |
| PATCH | behaviour fix, same ABI | unchanged |

File `libfoo.so.2.4.1` with `SONAME libfoo.so.2`: `2.4.1` is the release, `2` is the ABI contract, so bumping `SOVERSION` is the moment a break ships.

```cmake
project(foo VERSION 2.4.1 LANGUAGES C)           # single source of truth
set_target_properties(foo PROPERTIES
    VERSION   ${PROJECT_VERSION}                 # file name: libfoo.so.2.4.1
    SOVERSION ${PROJECT_VERSION_MAJOR})          # SONAME:  libfoo.so.2
```
Setting `VERSION` without `SOVERSION` makes every release a new soname and forces every consumer to rebuild. In libtool terms: adding symbols bumps `age` and `current`; breaking them bumps `current` and resets `age` and `revision`. Verify the artifact, not the intent: `readelf -d libfoo.so | grep SONAME`, or `objdump -p libfoo.so | grep SONAME`.

## What counts as a break
| Break (MAJOR) | Safe (MINOR) |
|---|---|
| removed or renamed exported symbol | new exported symbol |
| changed signature, calling convention, or return type | new opaque type plus accessors |
| changed public struct layout, field order, or `sizeof` | growing a struct only the library allocates |
| changed an existing enum value | new enum member at the end, if no code switches on the full set |
| changed a macro's expansion or a feature macro's default | appending to an opaque-only API |
| inserting an entry in a function-pointer table | new symbols under a new version tag |

A consumer that writes `struct foo s;` baked `sizeof(struct foo)` into its binary, so a layout change breaks it even though every function still exists.

## ABI gate
```sh
abidw --abixf build/libfoo.so > abi/libfoo-2.4.1.abixf          # once per release: reference dump
abidiff --hdr1 include --hdr2 include abi/libfoo-2.4.1.abixf build/libfoo.so
abidiff --suppressions abi/priv.suppr --no-architecture ref.abixf build/libfoo.so
```
- `--suppressions` (or `--drop` / `--keep-tokens`) keeps private types from failing the gate; keep the list in the repo and review it, because an over-broad suppression hides real breaks.
- Alternative tool: `abi-compliance-checker -l foo -v 2.4.0 2.4.1`, which writes an HTML report plus a machine-readable compatibility log.
- Cheap checks that catch most breaks without libabigail: `nm -D --defined-only new.so | sort` diffed against the previous release for added or removed exports, and `readelf --dyn-syms new.so` diffed for a symbol that changed `TYPE` or `SIZE`.
- The CI job (YAML layout in c-ci-cd) fails on an incompatible diff and attaches the full `abidiff` report to the run, so the reviewer reads the diff instead of a red tick.

## Deprecation, changelog and tags
```c
#define FOO_DEPRECATED(msg) __attribute__((deprecated(msg)))
FOO_DEPRECATED("use foo_parse2()") int foo_parse(const char *s);
```
- Announce the deprecation in the MINOR that ships the replacement, keep the symbol for at least one full MAJOR after that, and record the planned removal date in the changelog.
- A one-time runtime warning (print once behind a flag) only where silent misuse is likely; never a per-call warning on a hot path.
- Each PR adds `changelog.d/<PR>.<type>.md` (`added`, `changed`, `deprecated`, `removed`, `fixed`, `security`); CI fails a PR with no fragment, so a release concatenates fragments under Keep a Changelog headings, newest first.
- Every breaking entry carries a migration line: old call, new call, and any define or flag that restores the old behaviour. The annotated tag carries that same text: `git tag -a -s v2.4.1 -F changelog.d/v2.4.1.md`.
- One version source of truth — a `VERSION` file or `project(... VERSION 2.4.1)` — with `LIBFOO_VERSION_MAJOR/MINOR/PATCH` generated from it, never hand-edited twice.

## Reproducible builds and source bundles
```sh
export SOURCE_DATE_EPOCH=$(git log -1 --pretty=%ct)             # deterministic timestamps
CFLAGS="-ffile-prefix-map=$PWD=. -fdebug-prefix-map=$PWD=/"     # no build paths in binaries
make dist DIST_DIR=dist   # or: git archive --prefix=foo-2.4.1/ -o dist/foo-2.4.1.tar.gz v2.4.1
sha256sum dist/foo-2.4.1.tar.gz > dist/sha256sums.txt
gpg --local-user "$REL_KEY" --detach-sign -a dist/foo-2.4.1.tar.gz
diffoscope a/foo-2.4.1.tar.gz b/foo-2.4.1.tar.gz                # two builds, byte-for-byte
```
Build in a pinned toolchain (container image by digest, not tag) so a rebuild next year matches. Normalise archive metadata: `--mtime=@$SOURCE_DATE_EPOCH --owner=0 --group=0`, sorted members, and for zip no `./` entries. A `dist-hook` runs the reproducibility and ABI checks before an artifact is kept.

## Distribution channels and support matrix
| Channel | Constraint you must respect |
|---|---|
| distro packages | unpacked tarball with the build system intact, no vendored copies of libraries the distro ships → c-libraries-and-packaging |
| distro maintainers | your earliest break detectors: Fedora and Debian rebuild bots find an ABI break before your users do, so send them the report |
| language packages, OS bundles | expect a static or vendored build and one binary per platform |
| flatpak, snap, AppImage | a tool ships its own runtime; the host's copy of your library is not yours |
| embedded SDK | ship the ABI report plus the exact toolchain pin (see c-cross-compilation) |

Declare the support matrix in the README (`2.x: security fixes until 2027-06; 1.x: EOL 2025-12`), keep `release/2.x` branches with cherry-pick discipline (security and regression fixes only, never features, ABI gate re-run so a backport cannot move the soname), and keep an EOL date once announced — distros plan migrations on it; extending is fine, moving it earlier is a broken promise.

## Rules
- Never bump a soname without an ABI report attached to the release, and never reuse a soname for an incompatible ABI.
- Never remove or change a public symbol in a MINOR or PATCH; deprecate first and remove at the next MAJOR at the earliest.
- Never set `VERSION` without `SOVERSION`, and never derive the soname from the patch level.
- Never tag a dirty tree, and never move or re-push a published tag.
- Never assemble the release changelog from `git log` after the fact; it comes from fragments.
- Never publish an unsigned artifact, or a build that was not made from the tag.
- Never announce an EOL date you do not intend to keep.

## Done when
- `readelf -d` on the shipped library shows the intended `SONAME`, and the file name matches the release version.
- `abidiff` against the previous release reports no incompatible change, or the MAJOR bump and the report are both in the release notes.
- The changelog lists every break with a migration line, and the annotated tag carries the same text.
- Two builds from the tag compare equal under `diffoscope`, and the published checksum and signature verify.
- A clean machine installs the published artifact and a consumer program builds and runs against it.
