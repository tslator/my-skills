---
name: c-make-builds
description: Use when writing or maintaining Makefiles. Covers pattern rules, automatic dependency generation with compiler flags, phony targets, out-of-tree and staged builds, parallel make safety, variables and recursion pitfalls. Not for choosing a build system (see c-build-system-selection), CMake generators (see c-cmake), kernel Kbuild (see c-kernel-build-and-configuration).
---

# Make-Based Builds

## Scope
In: one hand-written, non-recursive GNU Makefile for a C project — pattern rules, automatic
header dependency tracking, out-of-tree objects, phony targets, parallel safety, staged install.
Out (see other skills): tool choice → c-build-system-selection, CMake → c-cmake, Meson →
c-meson-ninja, autotools → c-autotools-legacy, Kbuild → c-kernel-build-and-configuration,
flag policy → c-compiler-linker-usage, foreign toolchains → c-cross-compilation.

## Workflow
1. **Confirm Make still fits**: more than ~20 sources, generated sources, host-versus-target
   tools, or multi-platform support → stop hand-writing, use c-meson-ninja or c-cmake.
2. **Write one Makefile at the repo root** and list sources with `$(wildcard ...)`. Never add a
   Makefile per subdirectory: recursive make cannot order across directories and defeats `-j`.
3. **Compile into a separate object directory** (`OBJ_DIR=obj`) so the source tree stays clean.
4. **Wire header dependencies** with `-MMD -MP` on every compile plus `-include $(DEPS)` at the end
   of the file. Without it, editing a header silently leaves stale objects behind.
5. **Declare every non-file target `.PHONY`**, or a stray file named `check` turns it into a no-op.
6. **Add `check` and `install`** so CI and packagers need no project-specific knowledge.
7. **Verify**: `make clean && make -j8` twice is byte-identical; `touch include/x.h` rebuilds
   exactly the objects that include it; `make -n` shows the intended flags on every line.

## Minimal non-recursive Makefile
```make
CC      ?= cc
CFLAGS  ?= -O2 -g
PREFIX  ?= /usr/local
DESTDIR ?=

SRC_DIR := src
INC_DIR := include
OBJ_DIR := obj
PROG    := prog
SRCS := $(wildcard $(SRC_DIR)/*.c)
OBJS := $(patsubst $(SRC_DIR)/%.c,$(OBJ_DIR)/%.o,$(SRCS))
DEPS := $(OBJS:.o=.d)

# Required flags live here so a user CFLAGS override cannot drop them.
ALL_CFLAGS := $(CFLAGS) -MMD -MP -I$(INC_DIR)
LDLIBS     :=
.DELETE_ON_ERROR:
.PHONY: all check clean install

all: $(PROG)
$(PROG): $(OBJS)
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $^ $(LDLIBS)

$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c | $(OBJ_DIR)
	$(CC) $(ALL_CFLAGS) -c -o $@ $<

$(OBJ_DIR):
	mkdir -p $@

check: $(PROG)
	tests/run.sh $(PROG)

clean:
	rm -rf $(OBJ_DIR) $(PROG)

install: all
	install -d $(DESTDIR)$(PREFIX)/bin
	install -m 0755 $(PROG) $(DESTDIR)$(PREFIX)/bin/

-include $(DEPS)
```

## Dependency generation
- `-MMD` writes `foo.d` beside `foo.o` listing non-system headers; that drives header rebuilds.
- `-MP` adds a phony target per header, so deleting or renaming a header does not abort the build
  with "no rule to make target".
- `-include $(DEPS)` (leading `-`) loads those files and stays quiet on the first build. Never
  hand-maintain a header list as a prerequisite — it always rots.

## Variable flavours
| Form | Expansion | Use for |
|---|---|---|
| `=` | recursive, re-expanded on every use | deferred values; risks infinite self-reference |
| `:=` | simple, expanded once at definition | every computed value (`OBJS`, `ALL_CFLAGS`) |
| `?=` | set only if currently unset | user knobs: `CC`, `CFLAGS`, `PREFIX` |
| `+=` | append, keeps the variable's flavour | adding warnings or include directories |

Command-line assignments (`make CFLAGS=-O0`) override `=` and `:=`, so use `override` only when the
build must win, and keep user knobs separate from internal variables so `-MMD` cannot be stripped.

## Parallel and recursion safety
- Create directories as **order-only prerequisites** (`| $(OBJ_DIR)`): `mkdir` runs once and the
  directory mtime does not force every object to rebuild.
- Never invoke a sub-make as bare `make`; use `$(MAKE)`, which forwards `MAKEFLAGS` and the
  jobserver. Write `+$(MAKE) -C sub` when the line is not already recognised as recursive.
- Prefer one top-level Makefile: with sub-makes `-j` multiplies and cross-directory ordering is
  invisible to make.
- `.DELETE_ON_ERROR:` removes a half-written object after a failed compile; without it the corrupt
  file looks up to date and the next link uses garbage.
- `clean` deletes generated artifacts only: never sources, vendored code, or a checked-in
  `compile_commands.json`. Put configuration state in `distclean`, not `clean`.

## Rules
- Never ship a Makefile without `-MMD -MP` and `-include $(DEPS)`; it is wrong even when every
  build so far happened to work.
- Never inject required flags with `CFLAGS +=`; put them in a separate internal variable.
- Never hard-code a compiler: use `CC ?= cc` and let the caller override (see c-cross-compilation).
- Never assume compile flags reach the link step; pass `-flto` explicitly (see c-compiler-linker-usage).
- Never add a second Makefile in a subdirectory to fix build order; add prerequisites instead.

## Done when
- `make -n` shows `-MMD -MP` plus the include path on every compile, and the libraries at link.
- `touch` on any header rebuilds exactly the objects that include it, and nothing else.
- `make clean && make -j8` succeeds from a clean checkout with no manual step, and a second
  `make -j8` rebuilds nothing.
- `make check` builds and runs the tests and fails the build when a test fails.
- `make install DESTDIR=$PWD/stage` writes everything under `$(DESTDIR)$(PREFIX)` and nothing
  outside it, and `make clean` leaves `git status` clean.
