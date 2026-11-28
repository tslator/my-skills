---
name: c-windows-msvc-portability
description: Use when a C project must build on Windows or with MSVC as well as GCC and Clang. Covers CRT differences, __declspec and calling conventions, warning and standard-flag parity, MSVC generators in CMake and Meson, missing POSIX headers and shims, path and newline pitfalls. Not for general portability rules (see c-undefined-behavior-and-portability), embedded cross toolchains (see c-cross-compilation), portable file APIs (see c-file-and-stream-io).
---

# Windows and MSVC Portability

## Scope
In: building one C tree cleanly with MSVC (`cl`/`clang-cl`) and GCC/Clang — standard and warning flag parity, CRT rules, `__declspec` export mechanics, calling conventions, POSIX shims, path and newline pitfalls, build-system wiring.
Out (see other skills): language-level portability and UB rules → c-undefined-behavior-and-portability, embedded cross toolchains → c-cross-compilation, portable stdio file handling → c-file-and-stream-io, ELF symbol visibility → c-libraries-and-packaging.

## Workflow
1. **Pin the standard**: MSVC defaults to a pre-C11 mode with MS extensions — pass `/std:c17` (or `/std:c11`) plus `/permissive-` for conformance mode, and always `/Zc:__cplusplus`; without it `__cplusplus` is stuck at `199711L` and feature detection in third-party headers lies.
2. **Match warnings**: `/W4` plus numbered opt-ins (`/w14062` for uncovered switch cases); MSVC warnings are numbered, so silence exactly one diagnostic with `/wdNNNN` and a comment, never a whole level.
3. **Translate GCC/Clang flags** with the mapping table below; keep both flag sets in the build, gated on the compiler id.
4. **Pin the CRT**: one CRT per process — `/MD` release, `/MDd` debug — never two CRTs across one DLL heap boundary.
5. **Shim missing POSIX APIs** per the table below, one file per shim under `src/port/win/`, declared behind the header the POSIX side uses.
6. **Wire the build** (CMake generator or Meson `--vsenv`) and add a Windows CI job building both `cl` and `clang-cl`.
7. **Verify**: clean `/W4 /permissive- /std:c17` build with zero warnings, `dumpbin /dependents` shows the expected CRT, tests pass on Windows.

## GCC/Clang → MSVC flag mapping
| GCC / Clang | MSVC | Notes |
|---|---|---|
| `-Wall` | `/W4` | closest warning-level equivalent |
| `-Wextra` | `/W4` + `/analyze` | no direct equivalent; `/analyze` covers some checks |
| `-O2` | `/O2` | |
| `-g` | `/Zi` + link `/DEBUG` | `/Zi` alone puts no debug info in the binary |
| `-fPIC` | not needed | Windows has no PIC requirement |
| `-fsanitize=address` | `/fsanitize=address` | real ASan on MSVC since VS2019 |
| `-DFOO=1` | `/DFOO=1` | |
| `-include foo.h` | `/FI foo.h` | forced include; use it for the port header |

`C4996` (the "unsafe" CRT functions such as `strcpy`) is silenced by defining `_CRT_SECURE_NO_WARNINGS` once in the build, deliberately — never sprinkled per file.

## CRT rules
- The UCRT is one shared runtime: `/MD` dynamic release, `/MDd` debug. Mixing CRTs across a DLL boundary is undefined for heap memory — memory `malloc`'ed in a DLL must be `free`'d in the same CRT, so libraries that allocate for callers export alloc/free pairs.
- Debug/release mixing surfaces as `_ITERATOR_DEBUG_LEVEL` mismatch linker errors (C++) or heap corruption (C): match `/MDd` with `/MDd`, never link a release lib into a debug binary.
- Leak checking without ASan: `#define _CRTDBG_MAP_ALLOC`, include `<crtdbg.h>`, call `_CrtDumpMemoryLeaks()` at exit — the MSVC stand-in for a leak check; use `/fsanitize=address` for real ASan.
- Shipped binaries need the VC++ Redistributable installed (or a static `/MT` CRT); state which one the project uses.

## Export and portability macros
`__declspec(dllexport)`/`dllimport` plus the import-library model: linking a DLL's `.lib` records the imports; ELF uses visibility attributes instead (see c-libraries-and-packaging). Canonical block:
```c
#if defined _WIN32 || defined __CYGWIN__
#  ifdef FOO_STATIC
#    define FOO_EXPORT
#  elif defined FOO_BUILDING
#    define FOO_EXPORT __declspec(dllexport)
#  else
#    define FOO_EXPORT __declspec(dllimport)
#  endif
#else
#  define FOO_EXPORT __attribute__((visibility("default")))
#endif
#if defined _MSC_VER
#  define FOO_INLINE       static __forceinline
#  define FOO_THREAD_LOCAL __declspec(thread)
#  define FOO_DEPRECATED   __declspec(deprecated)
#else
#  define FOO_INLINE       static inline __attribute__((always_inline))
#  define FOO_THREAD_LOCAL _Thread_local
#  define FOO_DEPRECATED   __attribute__((deprecated))
#endif
```

`__declspec(align(n))` is MSVC's spelling of `_Alignas`; `__forceinline` and `__declspec(noinline)` map to `always_inline`/`noinline`. MSVC ignores `__attribute__((packed))` — put `#pragma pack(push,1)` behind a `FOO_PACKED` macro. `__attribute__((format(printf,1,2)))` has no MSVC equivalent; `/analyze` catches some of it.

## Calling conventions
- `__cdecl` is the C default on x86-64 for both compilers; on x86 (32-bit) the Win32 API uses `__stdcall` (`WINAPI`) and a mismatch is a stack-corruption bug.
- Annotate every callback the OS invokes (`BOOL WINAPI DllMain`, dialog and window procs: `CALLBACK` / `APIENTRY`); `__fastcall` is legacy 32-bit only.

## POSIX shims
| Missing on MSVC | Shim |
|---|---|
| `unistd.h`, `strings.h` (`sleep`, `getpid`, `access`, `strcasecmp`) | `Sleep` (ms), `_getpid`, `_access`, `_stricmp` |
| `gettimeofday` | `GetSystemTimePreciseAsFileTime` or `QueryPerformanceCounter` |
| `snprintf` | present since MSVC 2015 in the UCRT — never ship a private one |
| `getopt` | write a small portable one; do not depend on a platform |
| `pthread` | pthreads-win32/vsp or a thin wrapper — keep threading in one file |
| `sys/mman.h` | `CreateFileMapping` + `MapViewOfFile` |
| `dlfcn.h` | `LoadLibrary` / `GetProcAddress` → c-dynamic-loading-plugins |
| `sys/socket.h`, `arpa/inet.h` | Winsock: `WSAStartup`, `closesocket`, `SOCKET` is not an `int`, `WSAGetLastError` not `errno` → c-network-programming |
| `fork()` | does not exist — restructure or `CreateProcess` → c-processes-and-signals |
| `SIGALRM` | no `SIGALRM` on Windows; use a waitable timer or thread |
| `setenv` / `unsetenv` | `_putenv_s`, `_wgetenv` |

## Paths and newlines
- `\` vs `/`: most Windows APIs accept `/`, but not all — build paths with the platform separator or `PathCchCombine`, never string-concatenate.
- Text mode translates newlines: always `fopen(..., "rb")` for binary data → c-file-and-stream-io.
- Drive letters and UNC paths mean `/` is not the root and paths are case-insensitive; never split on `/` or lowercase to compare.
- `argv[0]` is not a usable executable path on some hosts (use `GetModuleFileNameA(NULL, ...)`); the 260-byte `MAX_PATH` limit needs the `\\?\` extended-length prefix and a `longPathAware` manifest entry.

## Build wiring and CI
- CMake: `-G "Visual Studio 17 2022"` or `-G Ninja` with `cl` in the environment; pin the runtime with `CMAKE_MSVC_RUNTIME_LIBRARY` set to `MultiThreaded$<$<CONFIG:Debug>:Debug>DLL`; gate flags with `if(MSVC)` / `$<C_COMPILER_ID:MSVC>` → c-cmake.
- Meson: `meson setup buildd --vsenv` (or a VS developer prompt) and the `c_std` option → c-meson-ninja.
- CI: a `windows-latest` runner with a `vsdevcmd` step, building both `cl` and `clang-cl` → c-ci-cd.

## clang-cl
`clang-cl` accepts MSVC flags, reads the MSVC headers, and links with the MSVC linker — the cheap middle path for `-Wextra`-quality diagnostics on Windows without rewriting the build. Any header that branches on the compiler must test `__clang__` alongside `_MSC_VER`, because clang-cl defines both.

## Rules
- Never compile without `/std:c17` (or `/std:c11`), `/permissive-`, and `/Zc:__cplusplus`.
- Never mix CRTs in one process; one `/MD`-family choice everywhere, vendored libraries included.
- Never define `_CRT_SECURE_NO_WARNINGS` per file; define it once in the build, with a comment.
- Always annotate OS-invoked callbacks with `WINAPI`/`CALLBACK`/`APIENTRY`; a calling-convention mismatch on x86 corrupts the stack.
- Never ship a private `snprintf` on MSVC 2015 or later.
- Keep each POSIX shim in one file; never scatter `#ifdef _WIN32` through logic files.
- Never assume `/` separators, case-sensitive paths, or that `argv[0]` is a usable path.

## Done when
- A fresh clone builds on Windows with the documented command at `/W4` with zero warnings.
- The flag mapping table is reflected in the build files behind compiler-id gates.
- All exports use the `FOO_EXPORT` block; `dumpbin /exports` lists exactly the public API.
- CI has a `windows-latest` job that builds and tests with `cl` (and `clang-cl` if used).
- No private `snprintf` and no scattered `_CRT_SECURE_NO_WARNINGS` remain in the tree.
