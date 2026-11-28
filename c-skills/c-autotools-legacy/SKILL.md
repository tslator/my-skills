---
name: c-autotools-legacy
description: Use when consuming or maintaining autotools projects. Covers configure and config.status flow, Makefile.am and configure.ac edits, AC_CHECK_FUNCS and header probes, libtool library conventions, pkg-config generation, bootstrapping from a clean checkout. Not for new-project build choice (see c-build-system-selection), modern CMake equivalents (see c-cmake).
---

# Autotools Legacy Projects

You consume and maintain autotools trees; you do not start new ones. Edit the `.ac` and
`.am` sources, regenerate, and treat everything the tools write as disposable output.

## Scope
In: bootstrapping a clean checkout, out-of-tree builds, `configure.ac` and `Makefile.am` edits,
feature probes and `HAVE_*` macros, libtool libraries, `pkg-config` generation, `make dist`,
bootstrap failures.
Out (see other skills): build-system choice → c-build-system-selection, modern builds → c-cmake
and c-meson-ninja, soname policy → c-release-and-versioning, packaging →
c-libraries-and-packaging, vendoring → c-dependency-management, hand-written make → c-make-builds.

## Workflow
1. **Find the entry point**: `ls configure configure.ac bootstrap autogen.sh`. A checked-in
   `configure` is a release tarball — run it; only `configure.ac` means bootstrap first.
2. **Bootstrap**: `./bootstrap`, else `./autogen.sh`, else `autoreconf -fi`. Record
   `autoconf --version`, `automake --version`, `libtool --version` — output is not portable.
3. **Configure out of tree**: `mkdir -p build && cd build && ../configure --help`, then re-run
   with the options you need; in-tree builds litter the tree and break `make dist`.
4. **Build, test, stage**: `make -j"$(nproc)" && make check`, then `make install
   DESTDIR=$PWD/stage` and inspect the staged file list before touching a real prefix.
5. **Regenerate after edits**: `autoreconf -fi` for `configure.ac`, `automake --add-missing`
   for `Makefile.am`, `config.status --recheck` to re-run configure with its old arguments.
6. **Verify** with `make distcheck`: it builds out of tree, runs `make check`, installs to a
   `DESTDIR`, and fails if the tarball is incomplete or the source tree was written into.

## Generated files: never edit, always regenerate
| Do not edit | Edit instead | Regenerate with |
|---|---|---|
| `configure` | `configure.ac` | `autoreconf -fi` |
| `Makefile.in` | `Makefile.am` | `automake --add-missing` |
| `config.h.in` | `configure.ac` (`AC_CONFIG_HEADERS`) | `autoheader` |
| `libtool`, `ltmain.sh`, `m4/libtool.m4` | `configure.ac` (`LT_INIT`) | `libtoolize --force` |
| `aclocal.m4`, `build-aux/*` | `ACLOCAL_AMFLAGS`, `configure.ac` | `autoreconf -fi` |

## configure.ac structure
```m4
AC_INIT([foo], [1.4.2], [bugs@example.com])
AC_CONFIG_HEADERS([config.h])       # config.h is generated from config.h.in
AC_CONFIG_MACRO_DIRS([m4])
AC_PROG_CC
AM_INIT_AUTOMAKE([1.16 foreign subdir-objects -Wall])  # foreign: no GNU files
LT_INIT
PKG_PROG_PKG_CONFIG
AC_CONFIG_FILES([Makefile src/Makefile libfoo.pc])
AC_OUTPUT
```

## Feature probes and the HAVE_ pattern
| Need | Macro | Result |
|---|---|---|
| function | `AC_CHECK_FUNCS([explicit_bzero])` | `HAVE_EXPLICIT_BZERO` defined or not |
| header | `AC_CHECK_HEADERS([sys/endian.h])` | `HAVE_SYS_ENDIAN_H` |
| library | `AC_CHECK_LIB([m], [floor], [], [AC_MSG_ERROR([libm required])])` | prepends `-lm` to `LIBS` |
| pkg-config module | `PKG_CHECK_MODULES([UNWIND], [libunwind >= 1.5])` | `UNWIND_CFLAGS`, `UNWIND_LIBS` |

Probe names are uppercased with `/` and `.` turned into underscores (`sys/endian.h` →
`HAVE_SYS_ENDIAN_H`); source guards use `#ifdef HAVE_X` only, never a hand-maintained list.

## Makefile.am essentials
| Goal | Variables |
|---|---|
| installable program | `bin_PROGRAMS = foo`, `foo_SOURCES`, `foo_LDADD` |
| static library | `lib_LIBRARIES = libfoo.a`, `libfoo_a_SOURCES` (underscore, not dot) |
| shared library | `lib_LTLIBRARIES = libfoo.la`, `libfoo_la_SOURCES`, `libfoo_la_LDFLAGS` |
| built but not installed | `noinst_PROGRAMS`, `noinst_LIBRARIES`, `noinst_HEADERS` |
| tests | `check_PROGRAMS`, `TESTS = t_basic.sh`, `TESTS_ENVIRONMENT` |
| headers and data | `nobase_include_HEADERS`, `dist_pkgdata_DATA`, `EXTRA_DIST` |
| flags | `AM_CPPFLAGS`, `AM_CFLAGS` globally; `foo_CPPFLAGS` per target |
| pkg-config file | `pkgconfig_DATA = libfoo.pc`, `EXTRA_DIST = libfoo.pc.in` |

Prefer per-target variables as soon as targets differ: put `$(UNWIND_CFLAGS)` and
`$(UNWIND_LIBS)` on the target that uses them, not on the `AM_*` globals.

## libtool conventions
- `.la` files are link-time metadata, not libraries; packaging usually deletes them.
- `-version-info current:revision:age` is **not** a version number: the soname is
  `libfoo.so.(current-age).age` and the installed file `libfoo.so.(current-age).age.revision`.
- New interface: `current++`, `age++`, `revision = 0`. Removed or changed interface: `age = 0`,
  `current++`, `revision = 0`. Implementation only: `revision++`.

## Bootstrapping and build pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `aclocal-1.16 is missing` | tree generated by another automake | `autoreconf -fi` with the project's version |
| `PKG_CHECK_MODULES` unknown to configure | macro files not copied in | `autoreconf -i`, or export `ACLOCAL_PATH` |
| local `m4/` macros not found | macro dir not searched | `ACLOCAL_AMFLAGS = -I m4` plus `AC_CONFIG_MACRO_DIRS([m4])` |
| `config.h: No such file` | configure not run, or stale in-tree state | build from `build/`, re-run `../configure` |

## pkg-config generation
Ship `libfoo.pc.in` with `@VAR@` placeholders, list it in `AC_CONFIG_FILES([libfoo.pc])`, install
it with `pkgconfig_DATA`, and keep the template in `EXTRA_DIST`. Minimum fields: `Name`,
`Version: @PACKAGE_VERSION@`, `Cflags: -I@includedir@`, `Libs: -L@libdir@ -lfoo`, plus
`Libs.private` for static links; verify with `pkg-config --modversion libfoo`.

## Rules
- Never edit a generated file to make a build pass; fix the `.ac` or `.am` source and regenerate.
- Never commit regenerated output from a tool version the project does not use.
- Never run `configure` in the source directory for CI or release work; always use a build dir.
- Never treat `-version-info` as the package version, and never raise `age` across an ABI break.
- Never add a probe that fails silently: `AC_CHECK_LIB` needs an `AC_MSG_ERROR` branch.
- When modernizing, wrap the existing build one target at a time (see c-cmake, c-meson-ninja).

## Done when
- A fresh clone bootstraps with one recorded command sequence and `git status` is clean after an
  out-of-tree build.
- `make check` passes in the build directory and `make distcheck` passes before a release.
- Every `HAVE_*` used in source comes from a probe in `configure.ac`, and `config.h.in` regenerated.
- `make install DESTDIR=...` stages only intended files and `pkg-config --modversion libfoo` is right.

