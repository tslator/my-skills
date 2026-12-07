---
name: cpp-make-and-legacy-builds
description: Use when maintaining Makefiles or integrating vendor and legacy build systems into C++ work. Covers GNU Make patterns and pitfalls, dependency generation, out-of-tree builds, wrapping vendor build systems, incremental migration to CMake or Meson. Not for new-project build choices (see cpp-project-setup), CMake modernization (see cpp-cmake), CI caching (see cpp-ci-cd).
---

# Make and Legacy Build Maintenance

## Scope
In: GNU Makefiles for C++ projects, automatic header dependency generation, out-of-tree object layouts, non-recursive structure, wrapping vendor and autotools builds, and the migration ladder to CMake or Meson.
Out (see other skills): choosing a build system for a new project → cpp-project-setup; CMake targets, presets, and modernization → cpp-cmake; Meson projects → cpp-meson-ninja; pipeline caching and matrices → cpp-ci-cd; which flags a configuration should carry → cpp-compiler-linker-usage; compiler and SDK selection → cpp-toolchain-management.

## Workflow
1. **Classify the build** before touching it:
   - Own Makefile — maintain directly with the patterns below.
   - Vendor or third-party Makefile — wrap it, never edit it in place.
   - Autotools or in-tree CMake vendor — drive it out-of-tree from a wrapper target.
2. **Fix dependency generation first.** Without `-MMD -MP` generation every later fix is unsound: stale objects rebuild late or never. Add it before anything else.
3. **Force out-of-tree objects**: mirror the source tree under `build/<cfg>/` with order-only directory prerequisites; nothing is written under `src/`. One directory per configuration (debug, release, sanitizer).
4. **Flatten recursion where it is cheap**: replace `$(MAKE) -C subdir` loops with one top-level Makefile that `include`s per-directory fragments. Keep recursion only where subdirectories are independently buildable deliverables; then always invoke `$(MAKE)`, never `make`, and pass knobs through `export`.
5. **Hunt latent dependency bugs**: run `make --shuffle=random -j"$(nproc)"` (GNU Make 4.0+) on a clean tree periodically; an order-dependent failure is a missing prerequisite — fix the prerequisite, never paper over it with `.WAIT`.
6. **Wrap vendor builds** per the table below. Each wrapper exposes exactly two targets (`vendor-build`, `vendor-install DESTDIR=…`) and records which variables the vendor honors.
7. **Migrate incrementally** with the ladder below when the project moves to CMake or Meson; each ported target proves equivalence before the next one starts.
8. **Verify**: `touch` a widely-included header and only its dependents rebuild; `rm -rf build/ && make` succeeds; a `--shuffle=random` clean build exits 0; `git status` shows no artifacts.

## Dependency generation and out-of-tree layout
```make
CXX      ?= g++
CXXFLAGS ?= -std=c++17 -O2
CFG      ?= debug
OBJDIR   := build/$(CFG)
SRCS     := $(shell find src -name '*.cpp')
OBJS     := $(patsubst src/%.cpp,$(OBJDIR)/%.o,$(SRCS))
DEPS     := $(OBJS:.o=.d)

$(OBJDIR)/%.o: src/%.cpp | $(OBJDIR)
	$(CXX) $(CXXFLAGS) -MMD -MP -c $< -o $@

$(OBJDIR):
	mkdir -p $(OBJDIR)

-include $(DEPS)
.PHONY: all clean
```
- `-MMD` writes header dependencies beside each object; `-MP` emits phony stubs so deleting a header does not break the build with "No rule to make target".
- The `| $(OBJDIR)` order-only prerequisite stops directory timestamps from forcing rebuilds.
- Never hand-maintain header dependency lists; when a legacy tree has them, delete them in the same commit that adds `-MMD`.
- Prefer `find` or `$(wildcard)` over `$(shell ls)`; with generated sources, list them explicitly and add them to `OBJS` so their rules are visible.

## Wrapping vendor build systems
| Vendor kind | Wrapper recipe | Watch for |
|---|---|---|
| Plain Makefile | `$(MAKE) -C vendor CXX=$(CXX) CXXFLAGS='$(CXXFLAGS)'` | hard-coded `CXX =` (not `?=`) in the vendor file — carry a patch in `patches/`, never an in-place edit |
| Autotools | `mkdir build/vendor && cd build/vendor && ../configure --prefix=$(PWD) && $(MAKE)` | vendors that write into their own tree anyway; check `git -C vendor status` after a build |
| CMake or Meson vendor | configure out-of-tree from the wrapper, pin its build type to the wrapper's `CFG` | the vendor defaulting to a different C++ standard than the project |
| Prebuilt blobs | copy into `build/vendor/` with a recorded checksum | unverifiable provenance → cpp-reproducible-builds-and-supply-chain |

## Migration ladder to CMake or Meson
| Phase | Action | Exit criterion |
|---|---|---|
| 1 Wrap | Makefile stays the driver; new code flows through it | dependency generation and out-of-tree builds work |
| 2 Shadow | CMake builds the same targets beside the Makefile in `build-cmake/` | both produce the same artifact list and pass the same tests |
| 3 Port leaves | static libraries first, then executables, one target per commit | each ported target is deleted from the Makefile in the same commit |
| 4 Delete | remove the Makefile once nothing but generated code uses it | CI runs only the new system → cpp-ci-cd |

Prefer Meson over CMake only when the project already uses it; the ladder is identical either way, and target syntax comes from cpp-cmake or cpp-meson-ninja.

## Rules
- Never edit a vendor Makefile in place; carry changes as patches applied by the wrapper, or vendor a patched copy with recorded provenance.
- Never build into the source tree; every object, binary, and `.d` file lives under `build/<cfg>/`.
- Never call `make` inside a recipe; use `$(MAKE)` so `-j` and variable overrides propagate.
- Never mix configurations in one object directory; a configuration switch is a new `build/<cfg>/`, not a `make clean`.
- Prefer `?=` for `CXX`, `CXXFLAGS`, and `LDFLAGS` so CI and distro packagers can override without editing.
- Prefer `.PHONY` on every target that is not a file; a checked-in file named `test` silently disables `make test`.
- Never keep a hand-written header dependency list once `-MMD` is in place.

## Done when
- Touching a shared header rebuilds exactly the translation units that include it (verified with `make -n` or a timed rebuild).
- A clean `make --shuffle=random -j` from an empty `build/` exits 0 with no order-dependent failures.
- `git status` is clean after a full build; every artifact path is ignored.
- Each wrapped vendor has a wrapper target, a recorded list of the variables it honors, and an unmodified vendor tree (`git -C vendor status` clean, or its patches are listed).
- If migration is in progress, the current ladder phase is recorded and every ported target is absent from the Makefile.
