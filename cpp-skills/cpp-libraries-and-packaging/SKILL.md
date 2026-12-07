---
name: cpp-libraries-and-packaging
description: Use when building static or shared C++ libraries and distributing consumable packages. Covers static versus shared trade-offs, export macros and visibility, CMake package config, Conan and vcpkg packaging, version and soversion, dependency metadata. Not for ABI evolution policy (see cpp-abi-and-binary-compatibility), third-party intake (see cpp-dependency-management), release process (see cpp-release-and-deployment).
---

# C++ Libraries and Packaging

## Scope
In: the static-versus-shared decision, export macros and symbol visibility, install and export rules that produce a consumable CMake package config, `VERSION`/`SOVERSION` assignment, dependency metadata for consumers, and Conan/vcpkg package recipes for libraries you distribute.
Out (see other skills): interface evolution and ABI checking policy → cpp-abi-and-binary-compatibility; taking third-party code in → cpp-dependency-management; version-number policy, changelogs, registry publishing process → cpp-release-and-deployment; CMake target wiring syntax → cpp-cmake; visibility and optimization flag semantics → cpp-compiler-linker-usage.

## Workflow
1. **Decide link model** from the static/shared table; default to static and require a listed reason to ship shared. Record the decision in the README.
2. **Set the version triple** `MAJOR.MINOR.PATCH` in one place (a CMake `project(version ...)` or `VERSION` target property) and derive everything else from it; for shared libraries set `SOVERSION` to the ABI major.
3. **Hide everything by default**: build with hidden visibility and mark only the public API with an export macro (generated header preferred over hand-written). A shared library built with default visibility is not done.
4. **Write install and export rules** with `install(TARGETS ... EXPORT ...)` plus `CMakePackageConfigHelpers`; the generated config must pull transitive public dependencies via `find_dependency`.
5. **Declare dependency metadata**: public dependencies appear in the package config and in the package recipe; private ones are linked but never named in the consumer interface.
6. **Add the package recipe** (Conan 2.x `conanfile.py` or vcpkg port) only when distributing outside the repo; internal consumers use the install prefix or FetchContent instead.
7. **Verify**: a separate smoke project outside the repo runs `find_package(<Lib> <major> REQUIRED)` against the install prefix (or the built package), links the namespaced target, and builds; `readelf -d` (Linux) or `dumpbin /headers` (Windows) shows the expected SONAME.

## Static versus shared
| Situation | Model | Why |
|---|---|---|
| Default for internal libraries and applications | static | no runtime deployment, whole-program optimization possible, no ABI surface |
| Many executables share one large library on the same machine | shared | memory and disk savings outweigh link complexity |
| Library must be replaceable without relinking consumers (plugins, hotfix) | shared | stable boundary required → cpp-abi-and-binary-compatibility |
| License requires dynamic linkage (LGPL dependency) | shared | static linking would trigger the relink obligation |
| Cross-compiler or cross-distro distribution of a C++ API | shared, thin C-style boundary | STL/ABI mismatch across toolchains → cpp-abi-and-binary-compatibility |
| Windows DLL exporting STL types across the boundary | avoid | export/import discipline cost; prefer static or a C boundary |

## Version and soversion
```cmake
project(mylib VERSION 2.3.1 LANGUAGES CXX)
set_target_properties(mylib PROPERTIES
  VERSION 2.3.1        # full version in the file name: libmylib.so.2.3.1
  SOVERSION ${PROJECT_VERSION_MAJOR})  # SONAME: libmylib.so.2
```
- Bump `SOVERSION` only on an ABI break (major semver); a source-compatible but ABI-breaking change without a soversion bump corrupts every installed tree → cpp-abi-and-binary-compatibility.
- Static libraries carry no soversion; their version lives only in package metadata.
- `write_basic_package_version_file(... COMPATIBILITY SameMajorVersion)` matches the soversion rule: consumers requesting `2.0` accept `2.3.1`, reject `3.0`.

## Export macro and visibility
```cmake
set_target_properties(mylib PROPERTIES
  CXX_VISIBILITY_PRESET hidden
  VISIBILITY_INLINES_HIDDEN ON)
include(GenerateExportHeader)
generate_export_header(mylib BASE_NAME MYLIB)   # provides MYLIB_EXPORT / MYLIB_NO_EXPORT
```
Every public class or function is annotated `MYLIB_EXPORT`; everything else stays hidden. On Windows the generated header emits `__declspec(dllexport/dllimport)`; static consumers compile with `MYLIB_STATIC_DEFINE`. Never export a class that holds STL members unless the boundary is same-toolchain by contract.

## CMake package config
```cmake
include(CMakePackageConfigHelpers)
install(TARGETS mylib EXPORT MyLibTargets
  RUNTIME DESTINATION bin LIBRARY DESTINATION lib
  ARCHIVE DESTINATION lib INCLUDES DESTINATION include)
install(EXPORT MyLibTargets NAMESPACE MyLib::
  DESTINATION lib/cmake/MyLib FILE MyLibTargets.cmake)
configure_package_config_file(cmake/MyLibConfig.cmake.in
  "${CMAKE_CURRENT_BINARY_DIR}/MyLibConfig.cmake"
  INSTALL_DESTINATION lib/cmake/MyLib)
write_basic_package_version_file(
  "${CMAKE_CURRENT_BINARY_DIR}/MyLibConfigVersion.cmake"
  VERSION ${PROJECT_VERSION} COMPATIBILITY SameMajorVersion)
```
`MyLibConfig.cmake.in` calls `@PACKAGE_INIT@` then `find_dependency(fmt)` for each public dependency — never `find_package`, which leaks `REQUIRED` semantics into the consumer. Consumers always use `MyLib::MyLib`, even inside the project (alias the build target identically so both paths compile the same source).

## Package recipes
Conan 2.x (`conanfile.py`): `cmake_layout` + `CMakeToolchain`/`CMakeDeps`, `package()` via `cmake.install()`, then in `package_info()` set `self.cpp_info.set_property("cmake_file_name", "MyLib")`, `cmake_target_name = "MyLib::MyLib"`, `libs`, and `requires` for public deps only. vcpkg: a port directory with `vcpkg.json` (name, version, dependencies) and a CMake wrapper that forwards to upstream; publish from a git registry rather than the public catalog for internal libraries.

## Rules
- Never ship a shared library without `VERSION` and `SOVERSION`; the SONAME must carry the ABI major.
- Never build a shared library with default symbol visibility; hidden by default, `MYLIB_EXPORT` per public symbol.
- Never bump the soversion for source-level additions, and never skip the bump for an ABI break → cpp-abi-and-binary-compatibility.
- Never use `find_package` inside a generated package config; only `find_dependency` for public dependencies.
- Never name a private dependency in the consumer interface or package metadata; link it internally.
- Prefer the same namespaced target name (`MyLib::MyLib`) for the build tree and the installed package so consumer code never branches on origin.
- Never install third-party targets alongside your library; consumers get dependency metadata instead → cpp-dependency-management.

## Done when
- A smoke project outside the repository configures with `find_package(<Lib> <major> REQUIRED)` against the install prefix, compiles, links, and runs against the installed library.
- `readelf -d lib<lib>.so` shows `SONAME lib<lib>.so.<abi-major>`; the exported-symbol list (`nm -D --defined-only`) contains only public API symbols.
- The package config file calls `find_dependency` for every public dependency and none of the private ones.
- The README states the link model with its reason, the version scheme, and the exact consumer snippet.
- If distributed externally, `conan create` (or a vcpkg overlay install) succeeds in a clean environment and the resulting package passes the same smoke project.
