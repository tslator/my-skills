---
name: c-meson-ninja
description: Use when configuring Meson builds driven by Ninja. Covers meson.build structure, targets and dependencies, pkg-config dependency lookup, subprojects for vendoring, options and machine files for cross builds, test setup with meson test. Not for build-system choice (see c-build-system-selection), CMake projects (see c-cmake), subprojects policy (see c-dependency-management).
---

# Meson and Ninja

## Scope
In: writing and debugging `meson.build` files — project policy, targets, dependency
lookup, vendored subprojects, options, machine files, and test registration.
Out (see other skills): build-system choice → c-build-system-selection, CMake lists →
c-cmake, subprojects policy and CVE triage → c-dependency-management, cross toolchains →
c-cross-compilation, CI job matrix → c-ci-cd.

## Workflow
1. **Never edit `builddir/`**: it is generated output. Change `meson.build` or pass
   `-Doption=value`; re-run configuration with `meson setup --reconfigure builddir`, and
   `rm -rf builddir` when the cache is stale or the compiler changed.
2. **Put policy in `project()`** so every target inherits it: `default_options:
   ['c_std=c17', 'warning_level=3', 'werror=true']`. Per-target `c_args:` only adds.
3. **Wire targets through dependency objects** (`declare_dependency()`), never global
   include or link state — see Targets and dependencies.
4. **Resolve external libraries with `dependency()`**; add `fallback:` only for a library
   you actually vendor under `subprojects/`.
5. **Drive the build with the meson front-end** (`meson compile`, `meson test`); call
   `ninja` directly only to inspect the graph or rebuild one object.
6. **Verify**: `meson introspect builddir --targets`, `ninja -C builddir -t commands
   libwidget.so.p/src_widget.c.o`, `meson test -C builddir --print-errorlogs`.

## Everyday commands
| Task | Command |
|---|---|
| Configure | `meson setup builddir --buildtype=debugoptimized` |
| Reconfigure after an options change | `meson setup --reconfigure builddir` |
| Build all / one target | `meson compile -C builddir` / `meson compile -C builddir widget-test` |
| Run tests | `meson test -C builddir --print-errorlogs` |
| One suite, previous failures only | `meson test -C builddir --suite unit --rerun-fail` |
| Show / set options | `meson configure builddir`, `meson configure builddir -Dtrace=enabled` |
| Sanitizer build | `meson configure builddir -Db_sanitize=address,undefined` (see c-sanitizers-and-runtime-checks) |
| Read the build definition | `meson introspect builddir --targets` / `--dependencies` / `--buildoptions` |
| Cross build | `meson setup build-cross --cross-file scripts/aarch64.ini` |

## Minimal meson.build
```meson
project('widget', 'c',
  version: '1.4.0', license: 'MIT',
  default_options: ['c_std=c17', 'warning_level=3', 'werror=true',
                    'default_library=static'])

cc = meson.get_compiler('c')
inc = include_directories('include')
yaml_dep = dependency('libyaml', version: '>=0.2.5',
  fallback: ['libyaml', 'libyaml_dep'], default_options: ['tests=false'])
libwidget = library('widget', ['src/widget.c', 'src/render.c'],
  dependencies: [dependency('threads'), yaml_dep],
  include_directories: inc, install: true)
libwidget_dep = declare_dependency(link_with: libwidget, include_directories: inc)
executable('widget-demo', 'demo/main.c', dependencies: libwidget_dep)
test('unit', executable('widget-test', 'test/unit.c', dependencies: libwidget_dep),
  suite: 'unit', timeout: 30)
```

## Targets and dependencies
| Need | Use |
|---|---|
| Headers shared by in-tree targets | `include_directories('include')` on each target, so scope stays explicit |
| In-tree library used by other targets or tests | `declare_dependency()` object: one value carries includes, defines, link flags |
| System library | `dependency('libfoo', version: '>=1.2', modules: ['foo-x'])` — pkg-config lookup with version and module checks |
| Compiler-provided lib with no pkg-config file | `cc.find_library('m', required: false)` or `dependency('threads')` |
| One extra define for a single target | `c_args: ['-DWITH_TRACE']` |

## Subprojects and vendoring
- `meson wrap install libyaml` writes a pinned `subprojects/libyaml.wrap`; commit it, then
  `meson subprojects download`. `meson subprojects update` refreshes pinned wraps.
- Every wrap needs `source_hash`; never point one at a floating branch. Local fixes go in a
  `patch_directory`, not an edited copy of the upstream tree.
- Subprojects do **not** inherit your `default_options`. Silence them explicitly:
  `subproject('libyaml', default_options: ['werror=false', 'warning_level=1'])`.
- Which wraps are allowed and how CVEs are triaged → c-dependency-management.

## Options, generated headers, machine files
- Declare every knob in `meson.options` (`meson_options.txt` before Meson 1.1) and read it
  with `get_option()`. Use `type: 'feature'` (`enabled`/`disabled`/`auto`) for optional
  components, then branch on `get_option('trace').allowed()`.
- Generated headers: `configure_file()` fed by `configuration_data()` for probe results
  (`cc.has_function('explicit_bzero')`, `cc.has_header('execinfo.h')`); `custom_target()` or
  `generator()` for real code generation; the `i18n` module for gettext. Never commit output.
- Cross builds take a machine file: `[binaries]` (`c`, `ar`, `strip`), `[built-in options]`,
  and `[properties] needs_exe_wrapper = true` so `meson test` runs binaries through qemu or
  adb instead of skipping them. Toolchain setup → c-cross-compilation.

## Direct Ninja
- `ninja -C builddir <target>` rebuilds one target when a full `meson compile` is overkill; add `-j1` to expose link-order or race failures.
- `ninja -C builddir -t commands <obj>` prints the exact compiler line: the fastest proof that a flag reached one target and not the others.
- `ninja -C builddir -t graph | dot -Tsvg > g.svg` answers "why does this rebuild"; `-t targets all` lists every output ninja can produce.

## Anti-patterns
- `run_command()` at configure time: its output is frozen into the build definition and never refreshed on rebuild. Use `find_program()` with `custom_target()` or `generator()`.
- `add_project_arguments()` to satisfy one target: it recompiles every target and every subproject with flags they did not ask for.
- Hand-writing `.pc` files: `pkgconfig.generate(libwidget, subdirs: 'widget')` emits them with correct install-relative prefixes.
- Absolute paths, a compiler name, or `files()` outside the source tree in `meson.build`; `test()` without `timeout:` for anything that can block on I/O or a device.

## Rules
- Never hand-edit `build.ninja` or anything under `builddir/`; regenerate instead.
- Never use `run_command()` to capture state that can change between builds.
- Prefer `dependency()` over `cc.find_library()`; fall back only when no pkg-config file exists.
- Never let a vendored subproject inherit `werror=true`; pin it in the `subproject()` call.
- Run `meson format --inplace meson.build` before committing; CI runs `meson format --check`.
- Keep one build directory per configuration (`builddir`, `build-cross`, `build-asan`); never reconfigure one directory across incompatible settings.

## Done when
- `meson setup builddir && meson compile -C builddir && meson test -C builddir --print-errorlogs` succeeds from a clean checkout.
- `meson configure builddir` shows the intended `c_std`, `warning_level`, `werror`, and every project knob is declared in `meson.options`.
- `ninja -C builddir -t commands` shows target-specific flags on exactly the targets that need them, and no others.
- `meson introspect builddir --targets` lists only intended artifacts, and installed `.pc` files come from `pkgconfig.generate()`.
- `meson format --check` is clean, and the cross build configures from a machine file with no compiler name in `meson.build`.
