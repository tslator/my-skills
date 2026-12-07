---
name: cpp-abi-and-binary-compatibility
description: Use when shipping C++ binaries whose interfaces must stay compatible across releases. Covers symbol visibility and name mangling reality, runtime-library compatibility, interface evolution rules, ABI checking tools, stable boundaries and plugin contracts, ODR hazards. Not for source-level API design (see cpp-api-and-library-design), packaging mechanics (see cpp-libraries-and-packaging), C ABI export from C++ (see cpp-foreign-function-interfaces).
---

# ABI and Binary Compatibility

## Scope
In: which symbols a shipped library exposes and how they may evolve, name-mangling and visibility reality across toolchains, runtime-library and ABI-macro compatibility matrices, ABI-checking gates, stable boundaries and plugin contracts, one-definition-rule hazards across translation units and shared objects.
Out (see other skills): source-level API contracts → cpp-api-and-library-design, packaging and distribution mechanics → cpp-libraries-and-packaging, exporting a C ABI from C++ → cpp-foreign-function-interfaces, visibility and export build flags → cpp-compiler-linker-usage, soversion and release policy → cpp-release-and-deployment, vtable cost and hierarchy design → cpp-object-oriented-design.

## Workflow
1. **Classify the artifact**: application (no ABI contract), library linked by consumers you do not control, or plugin loaded into a host. Only the last two get ABI rules; record the classification in the README.
2. **Choose the boundary kind**: a C++ ABI is acceptable only when consumers use the same compiler family and runtime; otherwise commit to a stable boundary (pimpl or C-style interface). Consumers choosing their own toolchain → cpp-foreign-function-interfaces.
3. **State the mangling reality**: the Itanium ABI (GCC/Clang) and MSVC C++ ABI are mutually incompatible, and cross-DSO `dynamic_cast`/`typeid` needs the same compiler family and runtime; never ship a C++-mangled interface across families.
4. **Default to hidden visibility**: build with `-fvisibility=hidden` and mark the intended surface with the project's export macro; every exported mangled symbol is a permanent ABI commitment.
5. **Record the runtime-library matrix**: libstdc++ versus libc++, libstdc++ major version, and identical `_GLIBCXX_USE_CXX11_ABI`, exception and RTTI settings across every linked DSO; put the matrix in the package metadata.
6. **Apply the evolution table** to each proposed interface change; anything marked "No" becomes a new symbol name or a versioned namespace, never a silent in-place edit.
7. **Gate CI with ABI diffing**: dump the previous release with `abidw`, diff every change with `abidiff`, fail on incompatible changes; suppress only symbols documented as private.
8. **Design the plugin contract**: one exported entry point returning a versioned interface; new members are appended only; the host checks the version field before touching anything new.
9. **Sweep for ODR hazards**: identical layout-affecting flags across everything linked together, internal helpers in anonymous namespaces or with `static` linkage, no inline function or template with two different definitions.
10. **Verify**: `abidiff` clean against the baseline, a consumer built with the recorded toolchain links and runs, and the host rejects a stale plugin with an error, not a crash.

## Interface evolution table
| Change to an exported class or function | Compatible? | Why |
|---|---|---|
| Add a free, static, or non-virtual member function | yes | no layout or symbol change for existing callers |
| Add a data member | no | object size and member offsets change for every caller |
| Add a virtual function | end-of-class on Itanium, never on MSVC | vtable layout and slot order |
| Change a parameter type or add a defaulted parameter | no | mangling changes; callers bake the default in |
| Change base classes or member order | no | object layout changes |
| Make a non-virtual member virtual | no | inserts a vptr, shifts every offset |
A "no" row means: new symbol or versioned namespace, ship both generations if needed.

## Stable boundary patterns
| Pattern | Mechanism | Cost |
|---|---|---|
| pimpl | exported class holds `Impl*`; all members live in the source file | one indirection; class size is frozen, contents are free |
| C-style interface struct | function-pointer struct with a `size` or `version` field, filled by the library | manual dispatch; append-only discipline |
| Pure-virtual plugin interface | host and plugin agree on one abstract class; append new virtuals at the end only | Itanium-safe append; unsafe across MSVC versions |
| Factory + destroy pair | library allocates and frees; caller never uses `new`/`delete` across the boundary | the minimum for any cross-runtime boundary |

## ABI checking and inspection commands
```sh
abidw libfoo.so.2.1.0 --out-fn-name-only > v2.abixml   # baseline per release
abidiff v1.abixml v2.abixml --implicits-no              # CI gate: fail on breaks
nm -D --defined-only libfoo.so | c++filt               # audit the exported surface
readelf -p .comment libfoo.so                          # which compiler built this DSO
```
Keep the baseline XMLs in the repository or release artifacts; a gate with no stored baseline checks nothing.

## ODR hazards
- Inline functions or templates defined twice with different bodies (often from a differing macro or `-O`-dependent `assert` side effect): silent wrong-code bugs, no diagnostic.
- Layout-affecting flags mixed across DSOs: `_GLIBCXX_USE_CXX11_ABI`, `-fpack-struct`, exceptions/RTTI on versus off, `_LIBCPP_ASSERT` modes.
- Headers that define non-trivial static state: each DSO gets its own copy under `RTLD_LOCAL`, or they collide under `RTLD_GLOBAL`; make shared state an explicit singleton behind the exported surface.
- Name collisions between two libraries' internal symbols: hidden visibility plus anonymous namespaces for anything not exported.

## Rules
- Never export a symbol without the project's export macro while visibility defaults to hidden.
- Never change an exported class's size, member order, or vtable in a release that claims compatibility; adding a data member is always a break.
- Never mix `_GLIBCXX_USE_CXX11_ABI`, exception, or RTTI settings across linked DSOs; record them in the compatibility matrix.
- Never ship a C++-mangled interface consumed by a different compiler family.
- Never update the ABI baseline without a recorded, approved break; the baseline file changes in the same commit as the break.
- Prefer pimpl or a C-style boundary for any interface expected to outlive two major versions.
- Never pass STL types across a plugin boundary whose toolchain you do not control.

## Done when
- The exported surface (from `nm -D` or `abidw`) matches the intended list exactly; nothing leaked from internal code.
- `abidiff` against the previous release reports zero incompatible changes, or an approved break is recorded with its baseline update.
- The compatibility matrix (compiler family and major, standard library, ABI macros) is documented and CI builds a consumer against it.
- The plugin host version-checks before using new interface members, and loading a stale plugin fails with an error.
- An ODR audit finds no inline or template definition that differs across the linked DSOs, and all internal helpers use hidden or internal linkage.
