---
name: c-libraries-and-packaging
description: Use when building libraries for others to link. Covers static versus shared tradeoffs, visibility attributes and exported symbols, soname and symbol versioning, version scripts, pkg-config file authoring, header installation layout. Not for release policy and ABI reports (see c-release-and-versioning), plugin loading (see c-dynamic-loading-plugins), dependency discovery (see c-dependency-management).
---

# Libraries and Packaging

## Scope
In: producing a library artifact other code links against — linkage form, exported symbol
set, soname and version metadata, pkg-config file, installed headers.
Out (see other skills): release policy and ABI reports → c-release-and-versioning, runtime
loading → c-dynamic-loading-plugins, finding other projects → c-dependency-management,
interface shape → c-api-design, build wiring → c-cmake or c-meson-ninja.

## Workflow
1. **Decide static vs shared from the consumer's deployment**, not from preference. A library
   used by one binary in one container is fine static; one installed on many hosts should be
   shared with a versioned soname.
2. **Hide everything by default** (`-fvisibility=hidden` plus one export macro header), then
   verify the export set rather than assuming it.
3. **Attach version metadata at link time**: `-Wl,-soname,libfoo.so.2` and a version script
   that pins the exported symbols and their version tags.
4. **Ship a discovery file**: a `foo.pc` template (or the build system's generator) so
   consumers never hand-write flags.
5. **Install only public headers**, under a versioned directory, with the license file.
6. **Verify with the binary, not the build log**: `readelf -d`, `nm -D`, a clean-container
   install, and a consumer compiled against the installed tree only.

## Static versus shared
| Situation | Choice | Why |
|---|---|---|
| One executable, appliance or container image | static | one artifact, no runtime resolution, dead code stripped |
| Installed on many hosts, several consumers | shared | one copy upgraded without relinking consumers |
| Consumers link on platforms you do not control | both, from one build | static for embedding, shared for packaging |
| Plugin or optional feature | shared (see c-dynamic-loading-plugins) | loaded on demand |
| GPL-licensed dependency in a distributed product | decide with a human | static linking changes the obligation |

## Exported symbols
```c
/* include/foo_api.h — the only place visibility is spelled. */
#if defined(__GNUC__)
#  define FOO_API __attribute__((visibility("default")))
#else   /* MSVC uses __declspec(dllexport); other targets: empty */
#  define FOO_API
#endif
```
Compile the library `-fvisibility=hidden` and mark every public declaration `FOO_API`;
unmarked symbols stay internal, which also avoids collisions with a consumer's own helpers.
Pair it with a version script so the linker is the last word:
```text
/* libfoo.map — link with -Wl,--version-script=libfoo.map -Wl,-h,libfoo.so.2 */
FOO_1 {
    global: foo_new; foo_free; foo_parse;
    local:  *;
};
FOO_2 {
    global: foo_parse2;
} FOO_1;
```
The `local: *` line is what stops internal helpers from becoming an accidental ABI.

## Soname and symbol versioning
- File `libfoo.so.2.4.1`, soname `libfoo.so.2`. The soname major is the ABI contract: bump it
  only for a breaking change, and never reuse an ABI.
- Symbol version tags (`FOO_1`, `FOO_2`) let a new library keep serving binaries linked
  against the old set; add a tag per breaking release instead of replacing the old one.
- Static libraries have no soname, so an ABI break is invisible: encode the version in the
  file name (`libfoo-2.a`) or add a compile-time version check.
- Check the artifact: `readelf -d libfoo.so | grep SONAME`, `nm -D --defined-only libfoo.so`
  for the export set, `objdump -T` for version tags, `readelf -d consumer | grep NEEDED`.

## pkg-config file
```text
# foo.pc.in
prefix=@PREFIX@
libdir=${prefix}/@LIBDIR@
includedir=${prefix}/@INCLUDEDIR@/libfoo-2

Name: libfoo
Description: C parsing library
Version: @VERSION@
Requires:
Requires.private: libz >= 1.2.11
Cflags: -I${includedir}
Libs: -L${libdir} -lfoo
Libs.private: -lm -lpthread
```
- `Requires` lists dependencies whose types appear in your headers; `Requires.private` plus
  `Libs.private` say what a **static** consumer must also link. Getting this wrong is the most
  common static-link packaging failure.
- Test it as a consumer would: `PKG_CONFIG_PATH=/tmp/stage/lib/pkg-config pkg-config --cflags
  --libs foo` and `pkg-config --validate foo`.
- Generate it from the build system (Meson `pkgconfig.generate`, CMake
  `configure_package_config_file`) rather than maintaining two sources by hand.

## Header installation layout
- `$(prefix)/include/libfoo-2/foo.h` when the ABI is versioned: two majors can coexist and
  consumers opt in explicitly.
- One umbrella header includes the module headers; headers that only share code between your
  own translation units are never installed.
- Every installed header compiles standalone with the documented flags and needs no private
  define set first.

## Rules
- Never export a symbol that is not in the public header set, and never leave a public symbol
  hidden.
- Never ship a shared library without a soname, and never change a soname without an ABI
  report (see c-release-and-versioning).
- Never install a private header, and never bake a build-directory path into `Libs` or the
  pkg-config file.
- Never let a dependency's types appear in a public header without declaring it in `Requires`.
- Never ship a static-only library whose version is invisible to the consumer at build time.

## Done when
- `nm -D --defined-only` lists exactly the documented API, and `objdump -T` shows the intended
  version tags.
- `readelf -d` shows the expected `SONAME`, and a consumer's `NEEDED` entry matches it.
- A trivial consumer builds and runs from the staged install using only `pkg-config` output,
  for both shared and static linkage.
- The staged tree contains no private headers and no build-machine paths.
