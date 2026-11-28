---
name: c-code-organization
description: Use when structuring headers, translation units, and linkage. Covers public versus private headers, forward declarations, include order, internal linkage with static, extern discipline, one-definition rules, circular include fixes. Not for project layout (see c-project-setup), macro-based interfaces (see c-preprocessor-and-macros), stable published interfaces (see c-api-design).
---

# Code Organization

## Scope
In: what goes in which header and which translation unit, linkage choices, include
order, and breaking include cycles.
Out (see other skills): directory and build layout → c-project-setup, macro interfaces →
c-preprocessor-and-macros, published interface policy → c-api-design, symbol visibility
attributes and export maps → c-libraries-and-packaging.

C only; C++-specific guidance is out of scope for this area.
## Workflow
1. **One module = one public header + one or more source files.** The public header is
   the module's contract; everything else is private by default.
2. **Make every header self-contained**: it compiles alone. Test each header directly
   (`gcc -fsyntax-only -Iinclude include/project/widget.h`) or with a CI loop over all
   headers.
3. **Decide the visibility of each name as you write it**: `static` for file scope,
   `extern` only for the names the public header already declares, and a `_priv` or
   `_internal` header for cross-file private symbols inside one module.
4. **Order includes in every source file**: own header first, then project headers, then
   dependency headers, then system headers. The own-header-first rule proves the header
   is self-contained on every build.
5. **Break cycles by moving types, not by reordering includes.** If two headers need each
   other, one of them is declaring an incomplete type the other owns.
6. **Verify**: no duplicate definitions at link time, no header included twice through
   different paths, and a rebuild of one source file recompiles only its dependents
   (check with `-MMD` dependency files).

## What goes where
| Artifact | Contents | Linkage |
|---|---|---|
| `include/project/widget.h` | Public types, function prototypes, public constants, doc comments | exported |
| `src/widget.c` | Implementation, static helpers, static file-scope state | internal |
| `src/widget_internal.h` | Symbols shared by several files of the same module, never installed | `extern`, module-prefixed |
| `src/widget_priv.c` | Anything a test needs to reach but no caller should | internal, plus a test-only seam |

Rules of thumb: a public header includes only what its own declarations need (usually
`stdint.h`, `stddef.h`, and other public headers); a public header must not include a
private header; a private header may include a public one.

## Forward declarations versus includes
- Forward-declare a `struct` or `enum` when you only use a pointer to it. This is the
  cheapest way to cut rebuild fan-out and it is what makes an opaque type possible:

```c
/* widget.h — callers never see the layout. */
typedef struct widget widget;          /* opaque to callers */
widget *widget_new(void);
void    widget_free(widget *w);
```
- Include the real header in the source file that touches a member.
- Never forward-declare a function that a header already declares, and never forward-declare
  a `typedef` — typedefs require the complete type or the same typedef name in one place.
- C has no inline-function ODR problem like C++, but a non-`static` function defined in a
  header is a multiple-definition error: use `static inline` in headers.

## Linkage discipline
- Every file-scope variable and function that is not part of the module's interface is
  `static`. A non-`static` internal name is a global with someone else's name attached.
- Internal cross-file names still live in the global namespace: prefix them with the
  project and module token, e.g. `widget__parse_header`. The double underscore marks
  "private across files" without colliding with reserved patterns.
- `extern` declarations appear only in headers, never inline in a source file.
- `const` global tables belong in a source file with an accessor, or in the public header
  as `extern const` if the data is genuinely part of the interface; either way define it
  exactly once.
- One definition rule check: if two translation units can both define a name, one of them
  is wrong. Use `static` or rename.

## Breaking an include cycle
A cycle means a type dependency is pointing the wrong way. Fix in this order:
1. Move the shared type into a third header both may include (a `types.h` for the module).
2. Replace the full include with a forward declaration plus pointer-only use.
3. Move the function that needs both types up into a module that depends on both — never
   down into a leaf header.

Never "fix" a cycle by adding include guards around a cycle or by including in a specific
order; the cycle still makes at least one header non-self-contained.

## Splitting a large translation unit
Split along ownership, not line count: separate files for parse / validate / render, or
one file per public type. Do not split a module just to hide a bad design — a source file
that needs `extern` access to another file's statics is telling you the boundary is wrong.

## Rules
- Never declare a public function without a prototype in a public header.
- Never put a definition (other than `static inline` or a `typedef`) in a public header.
- Never include a private header from a public header, or a module header from an
  unrelated module without going through its public interface.
- Never use `extern` in a source file; include the header instead.
- Never rely on transitive includes: if a file uses a name, it includes the header that
  declares it.
- Never name a file-scope symbol without a project prefix, even a `static` one — it makes
  debugging and static analysis cheaper.

## Done when
- Each public header passes `gcc -fsyntax-only` on its own.
- Every file-scope symbol that is not exported is `static`; every exported name appears in
  exactly one public header.
- No include cycle exists: `gcc -M` output for the module is a DAG.
- Touching one private header rebuilds only that module's objects, not the whole tree.
