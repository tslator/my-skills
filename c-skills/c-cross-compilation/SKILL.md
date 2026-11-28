---
name: c-cross-compilation
description: Use when building for a machine other than the build host. Covers target triplets, toolchain binutils and sysroots, CMake toolchain files, Meson machine files, host-versus-target tool separation, running and testing foreign binaries with qemu-user. Not for MCU startup and linker scripts (see c-embedded-project-setup), kernel ARCH and CROSS_COMPILE (see c-kernel-build-and-configuration).
---

# Cross-Compilation

## Scope
In: build/host/target vocabulary, toolchain prefixes and binutils, sysroots, CMake toolchain files, Meson machine files, autotools `--host`/`--build` pairs, host-versus-target tool split, running foreign binaries under qemu-user, ccache keys, failure signatures.
Out (see other skills): MCU startup, linker scripts, flash layout → c-embedded-project-setup; kernel `ARCH`/`CROSS_COMPILE` → c-kernel-build-and-configuration; general flag policy → c-compiler-linker-usage; Windows and MSVC specifics → c-windows-msvc-portability; image and recipe integration → c-embedded-linux-integration.

## Workflow
1. **Name the three machines as triplets first**: *build* runs the compiler, *host* runs the output, *target* matters only when you build a compiler; in an ordinary cross build target = host and build ≠ host.
2. **Find the toolchain prefix** (`ls /usr/bin/*-gcc`, Debian `gcc-aarch64-linux-gnu`, vendor SDK `arm-poky-linux-gcc`) and export the whole binutils set — a host `ar` or `strip` on target objects corrupts archives silently.
3. **Validate the sysroot**: `aarch64-linux-gnu-gcc --print-sysroot`, `--print-search-dirs`, `--print-multi-directory`. It needs `usr/include`, `lib`, `usr/lib`, and `usr/lib/pkgconfig` for the target.
4. **Split host tools from target tools**: anything the build *runs* (codegen, `glib-mkenums`, `moc`, test harnesses) is compiled by the native compiler in its own build directory; anything it *ships* uses the cross compiler.
5. **Commit the cross config** as a toolchain file, machine file, or `--host=`/`--build=` pair — never as ad hoc shell exports.
6. **Handle anything that runs target code** — configure probes get cached answers, test binaries get an emulator (see the last two sections).
7. **Verify**: `file`, `readelf -h` for Machine and Class, `readelf -d` for `DT_NEEDED`, and confirm each `NEEDED` exists inside the sysroot.

## Triplets
Form `arch-vendor-os-abi`: vendor is nearly always ignored, the os field selects the CRT, startup files, and libc, and the trailing abi selects the calling convention and must match every prebuilt library you link.

| Machine | Triplet | Watch out |
|---|---|---|
| build machine | `x86_64-linux-gnu` | `config.guess` output; pass it as `--build=` |
| 64-bit ARM Linux, glibc | `aarch64-linux-gnu` | default Debian/Ubuntu cross prefix |
| 32-bit ARM Linux | `arm-linux-gnueabihf` | `arm-linux-gnueabi` is soft-float: different ABI, never mix |
| musl target | `aarch64-linux-musl` | different libc; never link glibc-built objects |
| ARM bare metal | `arm-none-eabi` | no OS, no libc startup → c-embedded-project-setup |

## Toolchain prefix and environment
| Variable | Value | Why |
|---|---|---|
| `CC` `CXX` `AR` `AS` `LD` `NM` `OBJCOPY` `STRIP` `RANLIB` | `aarch64-linux-gnu-*` | one prefix everywhere, or archives and symbols go wrong quietly |
| `--sysroot=` | `$SYSROOT` | pass it on link lines too, not only compiles |
| `PKG_CONFIG_LIBDIR` | `$SYSROOT/usr/lib/pkgconfig` | stops pkg-config answering with host libraries |
| `PKG_CONFIG_SYSROOT_DIR` | `$SYSROOT` | prefixes the `-I` and `-L` paths inside `.pc` files |
| `PKG_CONFIG_ALLOW_SYSTEM_CFLAGS` | `1` | keeps `-isystem /usr/include` when sysroot prefixing empties a `.pc` result |
| `CC` for build-machine tools | native `gcc` | build tools get their own directory and their own `CC` |

## Build-system cross config
**CMake toolchain file** — `cmake -DCMAKE_TOOLCHAIN_FILE=aarch64-linux-gnu.cmake`:
```cmake
set(CMAKE_SYSTEM_NAME Linux)          # target OS; setting it enables cross mode
set(CMAKE_SYSTEM_PROCESSOR aarch64)   # must match the compiler's target arch
set(CMAKE_C_COMPILER aarch64-linux-gnu-gcc)
set(CMAKE_SYSROOT $ENV{SYSROOT})
set(CMAKE_FIND_ROOT_PATH $ENV{SYSROOT})
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)  # host tools: search the build machine
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)   # libraries: sysroot only
```
`CMAKE_CROSSCOMPILING` becomes `TRUE`, so `find_library` and `find_package` search only under `CMAKE_FIND_ROOT_PATH`; that is what keeps host `/usr/lib` off the link line.

**Meson machine file** — `meson setup build --cross-file aarch64.ini --native-file native.ini`:
```ini
[binaries]
c = 'aarch64-linux-gnu-gcc'
ar = 'aarch64-linux-gnu-ar'
pkgconfig = 'pkg-config'    # a build-machine tool: never a cross-prefixed one
exe_wrapper = 'qemu-aarch64'
[host_machine]
system = 'linux'
cpu_family = 'aarch64'
endian = 'little'
[properties]
sys_root = '/opt/sysroots/aarch64'
needs_exe_wrapper = true    # false only if the build machine can run target binaries
```
`[binaries]` and `[host_machine]` describe the cross machine; a `--native-file` describes the build machine. They are not interchangeable.

**autotools** — `--host` names the machine the output runs on:
```sh
./configure --host=aarch64-linux-gnu --build=x86_64-linux-gnu --prefix=/usr \
  --with-sysroot=$SYSROOT --cache-file=aarch64.cache \
  PKG_CONFIG_LIBDIR=$SYSROOT/usr/lib/pkgconfig PKG_CONFIG_SYSROOT_DIR=$SYSROOT
```
`AC_CHECK_FUNCS` and `AC_TRY_RUN` compile *and run* a probe, so cross configure either aborts with `cannot run test program while cross compiling` or assumes the wrong answer. Put the answers in a committed cache file (`ac_cv_func_memcmp_working=yes`, `ac_cv_c_bigendian=no`, `ac_cv_have_decl_strlcpy=no`) and prefer an upstream or distro cross cache over a guess.

## Running foreign binaries
- `qemu-aarch64 -L $SYSROOT ./prog` — `-L` supplies the target loader and library path; without it an existing file reports `No such file or directory`.
- Register binfmt so `./prog` runs directly: `apt install qemu-user-static binfmt-support`, then `update-binfmts --enable qemu-aarch64`.
- Meson: `meson test --wrap 'qemu-aarch64 -L /opt/sysroots/aarch64'` or `exe_wrapper`; CMake and CTest: `set(CMAKE_CROSSCOMPILING_EMULATOR "qemu-aarch64;-L;$ENV{SYSROOT}")`.
- No emulator: cross-build the tests and run them on the device (see c-embedded-testing).

## ccache
- ccache hashes compiler identity plus preprocessed source; a wrapper compiler (`arm-poky-linux-gcc`) hides the real binary, so set `CCACHE_COMPILERTYPE=gcc` or `=clang`.
- Use one `CCACHE_DIR` per triple: sharing a cache between host and cross builds is how wrong-architecture objects surface weeks later. Two identical rebuilds must show hits in `ccache -s`.

## Failure signatures
| Message | Cause | Fix |
|---|---|---|
| `cannot find -lc` or `-lstdc++`, or `file` reports the wrong ELF class | sysroot has no target libc, or a multilib/triplet mismatch | recheck `--print-sysroot` and `--print-multi-directory` |
| `skipping incompatible /usr/lib/libfoo.so when searching for -lfoo` | host library on the search path | drop host dirs, set `PKG_CONFIG_LIBDIR`, put `$SYSROOT/usr/lib` first |
| `error: while searching for foo.pc` | pkg-config searching host directories | set `PKG_CONFIG_LIBDIR` and `PKG_CONFIG_SYSROOT_DIR` together |
| `cannot execute binary file: Exec format error` in configure or `make check` | a target binary ran on the build machine | cache variables or an exe wrapper |
| `undefined reference to __aeabi_uidiv` | soft-float objects linked with hard-float ones | match `gnueabi` versus `gnueabihf` across every input |

## Rules
- Never substitute `-m32` or `-march` on the build machine's compiler for a real cross toolchain, and never mix prefixes: `CC`, `AR`, `NM`, `STRIP`, `RANLIB`, `OBJCOPY` all use the same one.
- Never let a cross build run a target binary without an emulator wrapper or a cached configure answer.
- Never set `PKG_CONFIG_LIBDIR` without `PKG_CONFIG_SYSROOT_DIR`; a half-set environment silently returns host paths.
- Never hardcode an absolute sysroot in a committed toolchain or machine file, and never share one ccache directory between host and cross builds.
- Kernel and bare-metal bring-up are out of scope here → c-kernel-build-and-configuration, c-embedded-project-setup.

## Done when
- `file` and `readelf -h` report the intended architecture, ELF class, and ABI.
- Every `DT_NEEDED` in `readelf -d` resolves to a file inside the sysroot.
- Build-machine tools were compiled with the native compiler and ran during the build.
- The cross configuration is committed and reproduces the build from a clean checkout.
- The test suite runs under the emulator, or is skipped with the reason recorded.
