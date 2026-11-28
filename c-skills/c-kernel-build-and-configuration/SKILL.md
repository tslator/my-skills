---
name: c-kernel-build-and-configuration
description: Use when configuring and building the Linux kernel. Covers Kconfig symbols and dependencies, menuconfig and defconfig workflow, Kbuild targets and modules, ARCH and CROSS_COMPILE,ccache and distcc, dtc and image targets, minimal rebuild loops. Not for generic cross-toolchain setup (see c-cross-compilation), module-level Kbuild lines (see c-kernel-module-basics), QEMU test rigs (see c-kernel-testing).
---

# Kernel Build and Configuration

## Scope
In: Kconfig symbols and dependency semantics, defconfig/menuconfig workflow, Kbuild
targets, `ARCH`/`CROSS_COMPILE`, build acceleration, dtb/image targets, fast rebuild loops.
Out (see other skills): toolchain installation and sysroots → c-cross-compilation, out-of-
tree module Makefiles → c-kernel-module-basics, booting test rigs → c-kernel-testing,
runtime debugging → c-kernel-debugging-tracing.

## Workflow
1. **Start from the right base config**: `make defconfig` (generic), `make
   ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- <board>_defconfig` (board), or the distro's
   `/boot/config-$(uname -r)` via `make olddefconfig` — never edit `.config` by hand.
2. **Change config through Kconfig UI**: `make menuconfig` (or `--oldconfig`) so
   dependencies resolve automatically; a hand-edited `.config` silently drops symbols
   whose `depends on` is unsatisfied.
3. **Find the symbol before toggling**: `git grep -l "CONFIG_FOO" -- drivers/` plus the
   Kconfig stanza tells you who selects and who depends on it; `SELECT` ignores
   dependencies, `DEPEND` enforces them — that asymmetry explains most "my option vanished"
   mysteries.
4. **Build incrementally with the same environment**: `make -j$(nproc)`, and keep
   `ARCH`/`CROSS_COMPILE`/`CC` identical between runs or you trigger full rebuilds.
5. **Iterate on your subsystem**: `make drivers/gpu/drm/...` builds just that path;
   `make M=drivers/... modules` for module dirs → c-kernel-module-basics.
6. **Verify**: `readelf -h vmlinux` confirms architecture, `file` on the Image/fitImage
   matches the target, and the build log has zero new warnings (`W=1` for your dirs).

## Kconfig in practice
```kconfig
config MY_SENSOR
	tristate "My sensor driver"
	depends on I2C && OF
	select REGMAP_I2C
	help
	  Say M here if the sensor sits on an I2C bus behind an adapter
	  that may be a module.
```
- `bool` = y/n only; `tristate` = y/m/n — a driver that can be a module must be tristate,
  and anything it `select`s must also be tristate or you get the classic "loops" warning.
- `select` forces a symbol on (dangerous, ignores depends); `depends on` constrains
  visibility. Prefer `depends`; use `select` only for library-like helpers.
- Debug knobs to enable in any dev build: `CONFIG_DEBUG_KERNEL` umbrella, then per need
  `KASAN`, `LOCKDEP` (`PROVE_LOCKING`), `DEBUG_ATOMIC_SLEEP`, `KUNIT` → c-kernel-testing,
  c-kernel-debugging-tracing.
- `make localmodconfig` shrinks a distro config to just what your loaded modules need —
  the fastest path to a rebuildable dev kernel on x86.

## Kbuild targets and cross builds
```sh
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- defconfig
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j$(nproc) Image dtbs modules
make ARCH=arm64 INSTALL_MOD_PATH=$PWD/out modules_install dtbs_install
```
- `ARCH` names the kernel's arch spelling (`x86`, `arm64`, `riscv`), `CROSS_COMPILE` the
  toolchain prefix; export both in your shell profile for the board you work on daily →
  c-cross-compilation.
- Useful targets: `vmlinux` (uncompressed ELF for gdb), `Image`/`zImage`/`Image.gz`
  (bootable), `dtbs` (device trees via dtc), `modules`, `htmldocs` → c-kernel-testing for
  QEMU boot targets.
- `make dtbs` failures are device-tree syntax errors pointing at the `.dts` line; fix the
  binding, do not paper over with `-Wno-...`.

## Build speed
- `CCACHE_PREFIX`/`make CC="ccache gcc"` works and helps after `make clean`; bigger wins:
  don't `make clean`, use `make olddefconfig` diffs, and `localmodconfig`.
- `distcc`/`sccache` for farms; `make -j$(nproc)` is the floor, `nproc+2` often better.
- Keep the build tree on fast local disk; network filesystems murder small-file-heavy
  Kbuild.
- Never mix compilers between incremental runs (gcc→clang full rebuilds; also
  `CONFIG_LTO` changes force full rebuilds — dev kernels: LTO off).

## Rules
- Never hand-edit `.config`; always `menuconfig`/`olddefconfig`/scripts/config.
- Never use `select` for a symbol with dependencies the selector cannot guarantee.
- Never ship a defconfig with debug options left on "temporarily" — diff it against base.
- Never change `ARCH`/`CROSS_COMPILE`/compiler mid-iteration on the same build tree.
- Always build `dtbs` alongside the kernel when device trees changed.
- Always keep a pristine reference `.config` (committed or `make savedefconfig` output —
  minimal form) for diffing.

## Done when
- The kernel boots on target or QEMU (→ c-kernel-testing) with the intended config diff
  applied and nothing else changed.
- `make savedefconfig` output diffs against the base defconfig show only intended lines.
- Build is warning-free for touched directories with `W=1`.
- Modules install into a staging path with `INSTALL_MOD_PATH` (no writes to `/lib/modules`
  from CI).
- Rebuild after a one-line driver edit takes seconds, not minutes (incremental loop proven).
