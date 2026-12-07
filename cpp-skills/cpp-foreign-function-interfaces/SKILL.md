---
name: cpp-foreign-function-interfaces
description: Use when exposing C++ functionality through a C ABI or consuming foreign-function interfaces from other languages. Covers extern C discipline from the C++ side, exception and unwinding containment, layout-compatible boundary types, ownership transfer across the seam, callback and threading contracts, bindgen and cffi counterparts from the C++ perspective. Not for C-side ABI design (owned by the c-skills area and out of scope here), C++-internal API design (see cpp-api-and-library-design), symbol visibility mechanics (see cpp-abi-and-binary-compatibility).
---

# Foreign Function Interfaces

## Scope
In: exporting C++ through `extern "C"`, authoring the boundary header that foreign toolchains consume, exception and unwinding containment at every entry point, layout-compatible boundary structs, ownership transfer and create/destroy pairing, callback and thread-affinity contracts, keeping the header bindgen- and cffi-friendly.
Out (see other skills): C-side ABI design and C project conventions → out of scope for this area, C++-internal API design → cpp-api-and-library-design, symbol visibility and C++ ABI evolution → cpp-abi-and-binary-compatibility, C++ error taxonomy behind the seam → cpp-error-handling, wire formats and serialization → cpp-serialization-and-protocol-handling, thread-pool design under the seam → cpp-concurrency-and-coroutines.

## Workflow
1. **Fix the seam direction**: export a C API from C++, consume a foreign library's FFI, or both. The C header is the contract in every case — write it before implementing anything.
2. **Apply name discipline**: every symbol prefixed `<proj>_`, shaped `<proj>_object_verb`; unstable symbols carry a version suffix so two generations can coexist during migration.
3. **Write a pure-C, self-contained header**: includes limited to `<stdint.h> <stddef.h> <stdbool.h>`; opaque handles as `typedef struct ProjCtx ProjCtx;`; no C++ syntax and no clever macros — bindgen and cffi fail on macro-heavy headers, and that failure means the header is wrong.
4. **Implement inside `extern "C" { ... }`** in a C++ source file; remember `extern "C"` changes linkage only, never layout, so boundary structs still need explicit layout guarantees.
5. **Contain exceptions at every entry point**: wrap the body in `try`/`catch`, map failures to error codes, `catch(...)` last, and mark the boundary `noexcept` so a stray throw aborts in your process instead of unwinding into foreign code, which is undefined behavior there.
6. **Assign ownership per function**: every pointer-returning call names its owner in the doc comment; pair each `*_create` with a `*_destroy`; never hand out pointers into containers that may reallocate.
7. **Constrain boundary types**: fixed-width integers, `int32_t` flag fields instead of `bool` or `char`, explicit padding, and a `static_assert` on standard-layout and trivially-copyable for every struct that crosses.
8. **Contract the callbacks**: C function pointer plus `void* user_data`; document the calling thread and reentrancy rules; require a register/unregister pair so C++ never invokes a foreign callback after it was unregistered.
9. **Serve the foreign toolchain**: run bindgen (Rust) or cffi in API mode (Python) against the same header in CI; generated bindings must need zero hand-edits, otherwise fix the header, not the bindings.
10. **Verify**: the header passes `cc -fsyntax-only` as C, an exception-injection test shows each entry point returning a code, and a foreign-caller smoke test under ASan reports no cross-boundary frees.

## Boundary header and implementation shape
```c
/* proj.h — pure C, self-contained, bindgen-clean */
#include <stdint.h>
typedef enum { PROJ_OK = 0, PROJ_ERR_INVALID = 1, PROJ_ERR_INTERNAL = 2 } ProjStatus;
typedef struct ProjCtx ProjCtx;                 /* opaque handle */
ProjStatus proj_create(ProjCtx** out);
void       proj_destroy(ProjCtx*);
ProjStatus proj_process(ProjCtx*, const uint8_t* data, uint32_t len);
typedef int32_t (*ProjLogFn)(void* user, const char* msg);
ProjStatus proj_set_logger(ProjCtx*, ProjLogFn fn, void* user);
```
```cpp
// proj_ffi.cpp — one try/catch boundary per entry point
extern "C" ProjStatus proj_process(ProjCtx* ctx, const uint8_t* d, uint32_t n) noexcept {
    if (!ctx || (!d && n)) return PROJ_ERR_INVALID;
    try { ctx->self.process({d, n}); return PROJ_OK; }
    catch (const std::exception& e) { log(e); return PROJ_ERR_INTERNAL; }
    catch (...) { return PROJ_ERR_INTERNAL; }
}
```

## Ownership transfer across the seam
| Function shape | Owner of the memory | Freeing rule |
|---|---|---|
| `*_create` → handle | caller | only via the paired `*_destroy`, never `free`/`delete` |
| `*_message(...)` → borrowed pointer | library | valid until the next call on that handle from this thread |
| `*_dup(...)` → owned copy | caller | only via `*_free`, documented beside the function |
| error text (`*_last_error`) | library | per-handle buffer, copied out or used immediately |
| caller buffer + capacity in, filled out | caller | library writes at most capacity, returns bytes written |
Never let the side that did not allocate call the allocator's free; one owner, one matching free function, per function.

## Layout-compatible boundary types
| Crossing type | Rule |
|---|---|
| integers | `uint32_t`/`int64_t` from `<stdint.h>`; never `long`, `size_t`, or plain `int` across 32/64-bit seams |
| booleans | `int32_t` with 0/1, or `bool` only when `<stdbool.h>` is included on both sides |
| structs | standard layout, no virtuals, no base classes, explicit padding fields; `static_assert(std::is_standard_layout_v<T> && std::is_trivially_copyable_v<T>)` in the C++ side |
| strings | `const char*` UTF-8 plus explicit length when NUL-in-safe is not intended |
| handles | pointer to an incomplete type; internals change freely until the layout crosses |

## Rules
- Never let an exception cross the seam: every `extern "C"` entry point catches everything and returns a status code.
- Never expose C++ types — `std::string`, containers, classes with virtuals — in the boundary header.
- Never use `bool`, `size_t`, or `long` in a boundary struct shared across 32/64-bit or foreign-language callers.
- Never let the caller free library-allocated memory, or the library free caller-allocated memory; every allocation names one owner and one free function.
- Never invoke a foreign callback after its unregistration has returned; unregister synchronously.
- Prefer opaque handles over exposed structs; struct layout is frozen the moment it crosses the seam.
- Never overload or template an `extern "C"` symbol; the language forbids it, and name-mangling workarounds are a design smell.

## Done when
- The boundary header compiles standalone with a C compiler under `-Wall -Wextra` and includes nothing beyond the three standard headers.
- Every pointer-returning function documents its owner and has a matching free or destroy function in the same header.
- Every boundary struct carries the standard-layout and trivially-copyable `static_assert`s, or a documented reason it is opaque instead.
- An exception-injection test proves each entry point returns an error code rather than unwinding, and a foreign-caller smoke test passes under ASan.
- bindgen or cffi API mode generates bindings from the header in CI with zero hand-edits.
