---
name: cpp-code-organization
description: Use when structuring namespaces, headers, translation units, and module interfaces in C++ projects. Covers header versus source split, forward declarations and include hygiene, namespace design, named modules and header units trade-offs, internal linkage, pimpl compile firewall. Not for public interface contracts (see cpp-api-and-library-design), directory and standard baseline (see cpp-project-setup), build target wiring (see cpp-cmake).
---

# C++ Code Organization

## Scope
In: what goes in a header versus a source file, include order and forward-declaration policy, namespace layout and naming, internal linkage choices, when a pimpl or module boundary earns its cost, and adopting named modules or header units incrementally.
Out (see other skills): the shape of the public API itself → cpp-api-and-library-design; directory tree and language-standard baseline → cpp-project-setup; target and dependency wiring → cpp-cmake; ABI stability across releases → cpp-abi-and-binary-compatibility; template implementation technique → cpp-templates-and-concepts.

## Workflow
1. **Start from the include-what-you-use rule**: every header includes what it uses directly and nothing else; every source includes its own header first. Fix violations with `include-what-you-use` or the compiler's unused-include warnings, not by bulk-adding a mega header.
2. **Split declarations from definitions**: a header declares the interface; definitions go in a source file unless they must be visible (templates, `constexpr`, `inline`, or a deliberate header-only library). One logical module equals one `foo.h` plus one `foo.cpp`; split sources further only along rebuild-cost lines.
3. **Forward-declare to cut edges**: forward-declare a name when a header uses only pointers, references, or declarations of it; include the real header when it needs size, members, or inheritance. Rule of thumb: if a header change forces recompiling consumers that only hold a `std::unique_ptr<Impl>`, move the destructor's definition into the source (incomplete-type deleters need the full type at the destructor).
4. **Assign linkage**: anything not in a header gets internal linkage — anonymous namespace preferred; `static` for free functions and variables is equivalent but does not work for types. Never put definitions in headers without `inline` (ODR violations link silently wrong).
5. **Design namespaces**: one top-level project namespace, nested by subsystem (`proj::net::`); no `using namespace` at file scope in headers, ever. Reserve unnamed namespaces for translation-unit-private code, not as a substitute for `static` in headers.
6. **Decide on a compile firewall per hot header** using the pimpl versus module table. Apply it only where rebuild cost or ABI is measured or clearly expected; pimpl everywhere taxes every object.
7. **Adopt modules incrementally**: header units first (mechanical, both compilers), then named modules for new leaf modules; keep the CMake `CXX_MODULES` wiring out of this skill → cpp-cmake.
8. **Verify**: a full clean build's dependency graph shows no header including another project header that nothing in it references, and touching one leaf implementation header recompiles only its own translation unit plus direct includers.

## Header versus source placement
| Construct | Where | Why |
|---|---|---|
| Free functions, class methods | header declares, source defines | one definition, minimal rebuilds |
| Templates, `constexpr` functions | header (or module interface) | definition must be visible at use |
| `inline` helpers shared by 2+ sources | header, marked `inline` | ODR-safe single definition |
| Static data members | declared in header, defined in source | pre-C++17 needed it; C++17 `inline` variables allow header definition |
| Third-party types used only via pointer | forward declaration | keeps vendor headers out of the graph |
| `Impl` class of a pimpl | source only | consumers never see it |

Include order per file, enforced by clang-format `SortIncludes` plus include-cleaner: own header, C system, C++ standard, third-party, project.

## Linkage and namespace decisions
```cpp
namespace proj::net {
namespace {                       // internal linkage: this TU only
int parse_port(std::string_view s) noexcept { ... }
struct CacheEntry { ... };        // types cannot use static; use anon ns
} // namespace

void listener_run(Listener& l);   // external: declared in a header
} // namespace proj::net
```
- Nested namespace declaration `namespace proj::net {}` requires C++17; pre-17 toolchains need the nested-brace form.
- Never reopen `namespace proj { ... }` to "export" internals; if two translation units share it, it belongs in a private header with external linkage.

## Compile firewalls: pimpl versus modules
| Concern | Choose | Notes |
|---|---|---|
| Hide one vendor header from 50 consumers | pimpl | C++11-safe, one extra allocation; make the handle `std::unique_ptr<Impl>` with out-of-line destructor |
| Ship binary-only library, stable ABI | pimpl | private members can change between releases → cpp-abi-and-binary-compatibility |
| Cut full-project rebuild time, source ships | named modules (C++20) | GCC 14+/Clang 16+/MSVC 17.11 are workable; BMI handling still differs → cpp-cmake |
| Legacy tree, want module benefits now | header units (`import "foo.h";`) | mechanical conversion, no export lists, both major compilers support them |
| Small header, few includers | neither | a firewall costs more than it saves |

## Rules
- Never use `using namespace` at namespace scope in a header; it leaks into every consumer.
- Never define a non-inline function or variable in a header; duplicate symbols or silent ODR bugs follow.
- Never include a project header transitively on purpose; each file includes what it names.
- Never forward-declare into `std::` or add specializations there; include the real standard header instead.
- Never put a class definition in a header solely to satisfy a test; expose a seam instead → cpp-unit-testing.
- Prefer anonymous namespaces over `static` for file-local groups of functions and types; keep one style per file.
- Prefer a private header (`foo_internal.h`, not installed) for code shared by a module's own sources over duplicating declarations.
- Never adopt named modules wholesale in one commit; convert leaf modules first and keep headers building in parallel until the graph is cut over.

## Done when
- `include-what-you-use` (or the equivalent CI check) reports no unnecessary includes in project headers.
- Touching a leaf `.cpp` or private implementation header triggers at most one translation unit to rebuild in an incremental build.
- No header contains `using namespace`; no non-inline definitions live in headers; every file-local symbol has internal linkage.
- Every pimpl class defines its destructor and any special member that touches `Impl` in the source file, and the library builds with the `Impl` definition invisible to consumers.
- If modules were adopted: each named module has exactly one interface unit, and a fresh clean build succeeds on every supported compiler.
