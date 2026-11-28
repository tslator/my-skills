---
name: c-dynamic-loading-plugins
description: Use when loading code at runtime or designing a plugin interface. Covers dlopen and dlsym, RTLD semantics, plugin ABI stability and version checks, registration tables, weak symbols, symbol version maps, unloading hazards and dladdr diagnostics. Not for ordinary shared-library builds (see c-libraries-and-packaging), stable public API design (see c-api-design).
---

# Dynamic Loading and Plugins

## Scope
In: loading code at runtime through the POSIX dl API and the host/plugin contract — `dlopen`
flags, symbol lookup, ABI checks, registration tables, build wiring, unload hazards.
C only; C++-specific guidance is out of scope for this area.
Out (see other skills): soname and export policy → c-libraries-and-packaging, the C ABI to
other languages → c-language-interop, hardening flags such as CFI → c-binary-hardening,
untrusted paths and environment trust → c-secure-coding, sanitizer builds → c-sanitizers-and-runtime-checks.

## Workflow
1. **Freeze the ABI first**: one entry point, one integer version, one vtable with a `size`
   field; `plugin_abi.h` is the only file a plugin author needs.
2. **Load with `RTLD_NOW | RTLD_LOCAL`**: a missing entry point must fail `dlopen`, not a call.
3. **Validate before calling**: the ABI version first, then `size`, in both directions.
4. **Make mistakes compile-time**: hidden visibility, one exported symbol, `--no-undefined`,
   a soname, an rpath for private dependencies.
5. **Unload is best-effort**: explicit teardown, then `dlclose`, never while a thread or timer
   can still enter the module.
6. **Verify what is loaded**: `dl_iterate_phdr`, `/proc/self/maps`, `dladdr` on a live callback.

## Choosing dlopen flags
| Flag | Default choice | Effect |
|---|---|---|
| `RTLD_NOW` | yes | resolves every undefined symbol at load: a missing symbol fails `dlopen` |
| `RTLD_LAZY` | only for huge symbol sets | binds per symbol on first use: a typo surfaces mid-run |
| `RTLD_LOCAL` | yes | symbols stay out of the global scope: two plugins exporting `helper` cannot collide |
| `RTLD_GLOBAL` | never by default | publishes plugin symbols to later loads → silent interposition |
| `RTLD_NOLOAD` | diagnostics | reports whether the object is already resident |
| `RTLD_NODELETE` | last resort | keeps text mapped after `dlclose`; hides unload bugs, fixes none |

## Looking up symbols and unloading
```c
dlerror();                                        /* clear any stale message first */
plugin_init_fn init = NULL;
*(void **)(&init) = dlsym(handle, "plugin_init"); /* ISO C forbids casting to a fn pointer */
const char *err = dlerror();                      /* dlerror() returns AND clears: read once */
if (err == NULL && init == NULL) err = "plugin_init is NULL";
if (err != NULL) { fprintf(stderr, "%s: %s\n", path, err); return -1; }
```
`dlclose` decrements a refcount, so it is often a no-op: an earlier handle, a dependency, or a
second `dlopen` of the same file under another path keeps it mapped — never rely on it for
cleanup, call the plugin's own teardown first. Unloading while a thread or timer can still
enter the module faults on unmapped text; a `_Thread_local` destructor there is a known crash.

## The plugin contract
```c
/* plugin_abi.h — the whole boundary: integers, pointers, structs of those. */
#define PLUGIN_ABI_VERSION 3u
struct plugin_vtable {                /* host -> plugin, plus the return slot */
    unsigned size;                    /* host writes sizeof before the call */
    unsigned abi;                     /* host writes PLUGIN_ABI_VERSION */
    void *(*alloc)(void *user_data, size_t n);
    const struct plugin_api *plugin;  /* plugin writes its own table back here */
    void  *user_data;                 /* host context, first arg of every callback */
};
int plugin_init(struct plugin_vtable *host, unsigned host_abi); /* 0 or negative errno */
```
The plugin checks `host_abi == PLUGIN_ABI_VERSION` and `host->size >= sizeof *host` before
dereferencing anything; the host rejects a returned table whose `abi` or `size` is wrong. Every
callback carries `void *user_data`, so a plugin needs no global; optional host services are NULL
slots or `__attribute__((weak))` symbols, checked first. Plugins register into a host table.

## Build wiring
```sh
cc -std=c17 -O2 -g -fPIC -fvisibility=hidden -Wall -Wextra -c plugin_demo.c
cc -shared -o hello.so plugin_demo.o -Wl,-soname,hello.so \
   -Wl,--version-script,hello.map -Wl,--no-undefined -Wl,-rpath,'$ORIGIN/lib'
```
```text
/* hello.map — the entry point is the only visible symbol */
{ global: plugin_init; local: *; };
```
`--no-undefined` makes a missing host symbol a link error instead of a `dlopen` failure on a
customer machine; the version script (or `-fvisibility=hidden` plus one export macro) keeps the
export set at one symbol. `$ORIGIN` lets a plugin find a private library beside it (`readelf -d
hello.so | grep -E 'RPATH|RUNPATH'`).

## Operations and safety
- Never `dlopen` a world-writable or foreign-owned path: `open` with `O_NOFOLLOW`, `fstat` it,
  require `st_uid == geteuid()`, reject `st_mode & 0o022`.
- `LD_LIBRARY_PATH` and `LD_PRELOAD` are honoured by the loader: a setuid program must
  sanitise its environment first → c-secure-coding.
- A plugin built with a different libc or compiler is a C ABI seam → c-language-interop.
- Statics and TLS are per loaded object, so two paths to one file give two instances; a
  singleton registry inside a plugin is a bug, and `atexit` handlers can outlive the mapping.
- `dladdr(fn, &info)` names the object a live callback came from — use it in error messages.

## Testing
Build a fake plugin `.so` in the test suite: one good fixture recording calls into a
host-supplied buffer, plus broken ones (missing symbol, wrong `abi`, small `size`, undefined
symbol) asserting the host reports each distinctly. Under ASan, ASan must be first in the
process: `LD_PRELOAD=$(cc -print-file-name=libasan.so)` or `-shared-libasan` (see c-sanitizers-and-runtime-checks).

## Rules
- Prefer `RTLD_NOW | RTLD_LOCAL`; never `RTLD_GLOBAL` unless you can name the symbol published.
- Never call a vtable entry before the version and `size` checks pass.
- Never export a data symbol, and never export more than the entry point, from a plugin.
- Never free memory across the boundary that the other side allocated; callbacks carry `user_data`.
- Never rely on `dlclose` for cleanup, and never `dlclose` a module that may still be entered.
- Never `dlopen` a path you have not checked for ownership and mode.
- Never link a plugin without `--no-undefined`.
- Keep the boundary plain C: no C++ types or exceptions across it.

## Done when
- `nm -D --defined-only hello.so` lists exactly `plugin_init`; `ldd -r hello.so` is clean.
- A wrong-ABI plugin fails at `plugin_init` naming both versions, with no plugin code run.
- `dl_iterate_phdr` or `/proc/self/maps` lists exactly the intended plugin set.
- The suite builds and loads a fake plugin, and the ASan run of host plus plugins is clean.
