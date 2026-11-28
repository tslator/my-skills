---
name: c-language-interop
description: Use when exposing a C ABI for other languages or consuming them from C. Covers extern C discipline, layout-compatible structs, ownership across the boundary, cbindgen and bindgen, cffi and ctypes, ISO_C_BINDING, cgo constraints, callback and threading rules. Not for C++-only legacy refactoring (see c-legacy-c-modernization), symbol visibility (see c-libraries-and-packaging).
---

# Language Interop

The C ABI is the universal interchange between languages: platform-documented, stable across
releases, unmangled, no runtime on the caller's side. Every language reaches C through that
one seam, so the C surface is a hand-maintained contract nothing checks but review and tests.

## Scope
In: the C ABI surface itself — `extern "C"` discipline, shared-header content, layout and
ownership across the boundary, callbacks, error translation, binding tooling, seam builds.
Out (see other skills): C-only interface design policy → c-api-design, loading a library at
runtime → c-dynamic-loading-plugins, packaging the shared object → c-libraries-and-packaging;
C++ language guidance is a separate subject area, not a slug in this area.

## Workflow
1. **Pick the seam shape**: one shared library exporting a flat C surface; C++ stays behind a
   hand-written `extern "C"` facade and foreign languages bind to the C surface only.
2. **Write the shared header in the C subset** (table below) with the portable guard block.
3. **Fix ownership before types**: one owner per allocation, and the allocator exports
   `x_free`. Pass pointers, never structs by value.
4. **Fix the error contract**: `int` codes (0 success), translated from exceptions and panics.
5. **Make callbacks explicit**: an `extern "C"` function pointer plus `void *user_data`, with
   the thread it fires on and the pointer's lifetime documented.
6. **Generate the binding** for the target language, then diff it against the header —
   generators routinely drop `const` and variadics.
7. **Restrict exports** to the C surface (version script or visibility) and build `-fPIC`.
8. **Verify**: the header compiles under both `gcc -std=c11` and `g++ -x c++`, and a C smoke
   program exercises every exported symbol.

## extern "C": what it changes and what it does not
`extern "C"` changes **linkage and name mangling** only: not struct layout, alignment or
`sizeof`, and on some ABIs not the calling convention either (Windows 32-bit — be explicit).

```c
/* widget.h — the portable guard block, in every shared header. */
#ifndef PROJECT_WIDGET_H
#define PROJECT_WIDGET_H
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef struct widget widget;            /* opaque: layout never crosses */
int  widget_new(widget **out);
int  widget_set_name(widget *w, const char *utf8, size_t len);
void widget_free(widget *w);             /* freed by the owner, always */
#ifdef __cplusplus
}
#endif
#endif
```

### C++-only constructs that must never appear in a shared header
| Construct | Why it breaks the seam | Use instead |
|---|---|---|
| references (`T &`) | no C representation | `T *`, plus a length for buffers |
| default arguments, overloads | mangling, no C call syntax | one function, all arguments explicit |
| namespaces, classes, `new`/`delete` | mangling, C cannot allocate | name prefixes, opaque handles, `x_free` |
| exceptions | unwinding into a C frame is UB | `int` error codes |
| non-standard-layout structs | layout is implementation-defined | plain data, or hide the type |
| `bool` | not a C keyword before C23 | `stdbool.h` `bool` or `uint8_t` |
| `constexpr`, inline namespaces | different meaning per language | `enum` constants, `static inline` |

## Layout and ownership across the seam
- Layout is stable only for **standard-layout** types: no virtual functions, no base classes,
  no mixed access specifiers, no reference members. Opaque handles avoid the question.
- Pass pointers, not values: passing a struct by value is a calling-convention detail.
- Never let one language allocate and the other free; the owner exports `x_free`, and a Rust
  `Box::into_raw` pointer is released only by `Box::from_raw`.
- No `std::string`, `std::vector`, or any STL type in a C header. Strings are UTF-8
  `const char *` with an explicit `size_t len` wherever the length is known.
- C++ exceptions must not unwind into C: `catch (...)` at the boundary, return a code; wrap
  Rust entry points in `std::panic::catch_unwind`.

## Per-language tooling
| Language | Reach C with | Hard rules |
|---|---|---|
| C++ | hand-written `extern "C"` facade over a C++ core (recommended shape) | the facade owns the try/catch; no C++ types in the header |
| Rust | `extern "C"`, `#[repr(C)]`, `Box::into_raw`/`from_raw`, `catch_unwind`, cbindgen | never return a reference; `Result` becomes an error code |
| Python | CPython C API, cffi (preferred), ctypes, or pybind11 when embedding | hold the GIL for every `PyObject *`; balance `Py_INCREF`/`Py_DECREF`; ship a wheel |
| C#/.NET | P/Invoke `[DllImport]`, `CallingConvention.Cdecl`, `StructLayout(LayoutKind.Sequential)`, `Marshal` | prefer blittable structs; `GCHandle.Alloc` keeps a managed callback target alive; native memory is freed by the native side |
| Java | JNI: `JNIEXPORT`/`JNICALL`, `GetStringUTFChars` then `ReleaseStringUTFChars` | `FindClass` fails on a thread the JVM did not start — call `AttachCurrentThread` first |
| Go | cgo: `C.` types, `//export`, `runtime.KeepAlive` | never pass a Go pointer that contains Go pointers; free C memory with `C.free` |
| Zig, Swift, Obj-C | `@cImport`, a `module.modulemap`, Objective-C mixing | Swift exports with `@_cdecl`; keep Obj-C objects out of the C header |

## Build and test mechanics
```sh
gcc -fPIC -fvisibility=hidden -std=c11 -c src/*.c
gcc -shared -o libwidget.so src/*.o -Wl,--version-script=widget.map
# or: put __attribute__((visibility("default"))) behind a macro on every export
# widget.map:  { global: widget_*; local: *; };  only the C surface is exported
```
- `tests/abi_smoke.c`: a plain C program, linked against the built library, that calls every
  exported function, including a callback the library fires back into the caller.
- a header-compile test in CI on each shared header: `gcc -std=c11 -fsyntax-only` and
  `g++ -x c++ -fsyntax-only`, so a C++ leak fails on the commit that introduces it.

## Rules
- Never expose a C++ symbol, template, or STL type across the seam.
- Never let a C++ exception or Rust panic unwind into a C frame.
- Never free memory in a language that did not allocate it.
- Never share a struct layout that is not standard-layout; prefer an opaque handle.
- Never add a callback without `void *user_data` and a documented thread and lifetime.
- Prefer generating bindings from the header (cbindgen, cffi) over hand-copying signatures.

## Done when
- Each shared header compiles clean under both `gcc -std=c11` and `g++ -x c++`.
- `nm -D --defined-only libwidget.so` lists exactly the intended C surface.
- The C smoke program links against the built library and passes, callback included.
- Every allocation has a documented owner and a matching free function in the same library.
- No shared header holds a C++-only construct or an unbalanced guard block.
