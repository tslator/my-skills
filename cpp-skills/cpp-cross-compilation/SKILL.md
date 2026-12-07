---
name: cpp-cross-compilation
description: Use when building C++ for a machine other than the build host. Covers sysroots and toolchain files, host versus target tools, target library availability, multi-arch CI matrices, remote build and test strategies. Not for embedded target bring-up (see cpp-embedded-project-setup), CMake cross files (see cpp-cmake), Meson cross files (see cpp-meson-ninja).
---

# Cross-Compilation

## Scope
In: target triplets, sysroot assembly and verification, classifying build/host versus target tools, target library availability, multi-arch CI matrices, and strategies for building and testing when the target is not the host.
Out (see other skills): microcontroller bring-up, linker scripts, and startup → cpp-embedded-project-setup; CMake toolchain-file syntax → cpp-cmake; Meson cross-file syntax → cpp-meson-ninja; picking and pinning team toolchains → cpp-toolchain-management; Yocto and Buildroot recipes → cpp-embedded-linux-integration; sanitizer matrices → cpp-sanitizers-and-dynamic-analysis.

## Workflow
1. **Classify the cross kind**; it decides the toolchain source:
   - Same OS and libc (x86-64 host → `aarch64-linux-gnu`): the distribution's cross package is enough.
   - Different libc or OS (musl, Android, Windows): the vendor toolchain is mandatory (NDK, musl-cross, mingw-w64); do not improvise with binutils from one distro and headers from another.
   - Bare metal or RTOS → cpp-embedded-project-setup.
2. **Write the full triplet everywhere** it matters (build directories, CI job names, artifact names): `arch-vendor-libc-abi`, e.g. `aarch64-unknown-linux-gnu`, `arm-unknown-linux-musleabihf`, `aarch64-linux-androideabi24` where the API level is part of the ABI. A bare `arm-linux` name hides the ABI and causes hard-to-diagnose link failures.
3. **Assemble the sysroot** per the table, then verify the compiler actually uses it: `echo | <triplet>-g++ -E -v -x c++ /dev/null 2>&1 | grep -A2 'search starts'` must show the sysroot before any host path.
4. **Classify every tool** as target or build: compilers, linkers, `ar`, `strip`, `objcopy` are target tools; code generators (`protoc`, `flatc`, `moc`) must be built for the build machine. In Make, keep a separate `HOST_CXX`/`HOST_TOOLS` prefix; in CMake and Meson the build-side pattern is owned by cpp-cmake and cpp-meson-ninja.
5. **Audit target library availability before porting**: list what the sysroot provides (`<triplet>-pkg-config --list-all`, `ls <sysroot>/usr/lib/<triplet>/`); a missing library is a porting task or a static-vendoring decision → cpp-dependency-management, discovered now rather than at link time.
6. **Choose the test strategy by fidelity**, in this order: compile-only CI for targets with no runner; qemu-user plus `binfmt_misc` for compute-only tests (no timing, GPU, or device-dependent tests); real devices over SSH for everything else. Never run a target binary natively on the build host.
7. **Wire the CI matrix**: one job per triplet, toolchain installed from distribution packages, sysroot cached by content hash → cpp-ci-cd. Keep sanitizers and coverage on the native job only; sanitizer support on cross targets is inconsistent.
8. **Verify**: `file` reports the expected architecture and ABI; `readelf -d` NEEDED entries all resolve inside the sysroot; the test command runs under qemu-user or on the device and exits 0.

## Triplet and toolchain sources
| Target | Triplet | Toolchain source |
|---|---|---|
| arm64 Linux (glibc) | `aarch64-unknown-linux-gnu` | `g++-aarch64-linux-gnu` package |
| armv7 hard-float | `arm-unknown-linux-gnueabihf` | `g++-arm-linux-gnueabihf`; `eabihf` vs `eabi` is a hard ABI break |
| musl static | `x86_64-unknown-linux-musl` | musl-cross or a distro musl toolchain |
| Android | `aarch64-linux-android<API>` | NDK r26+ `llvm` toolchain only; the API level is part of the triplet |
| Windows from Linux | `x86_64-w64-mingw32` | `mingw-w64` package; win32 vs posix threads affects `std::thread` |

## Sysroots
| Source | How | When |
|---|---|---|
| Distribution multiarch | `dpkg --add-architecture arm64 && apt install libfoo-dev:arm64`; toolchain searches `/usr/aarch64-linux-gnu` | Debian/Ubuntu CI; cleanest option |
| Vendor SDK | Yocto/Buildroot SDK `environment-setup` script sets `--sysroot` and wrappers | production targets; the SDK is the ABI contract → cpp-embedded-linux-integration |
| rsync from device | `rsync -a root@dev:/usr/lib /usr/include /lib sysroot/` and record the image hash | last resort; unrecorded sysroots are unreproducible |
Point pkg-config at the sysroot or it silently mixes host headers into target builds:
```sh
export PKG_CONFIG_SYSROOT_DIR=$SYSROOT
export PKG_CONFIG_PATH=$SYSROOT/usr/lib/aarch64-linux-gnu/pkgconfig:$SYSROOT/usr/share/pkgconfig
```

## Building and testing without a native target
```sh
# qemu-user: register the binfmt handler once per CI image, then run target tests directly
qemu-aarch64 -L "$SYSROOT" ./build-arm64/app_test
# Real device: a ctest driver script makes remote tests a one-line change
# cmake -DCMAKE_CROSSCOMPILING_EMULATOR=/usr/bin/qemu-aarch64;-L;$SYSROOT  (syntax → cpp-cmake)
ssh target@dev 'mkdir -p /tmp/ci && tar x' < artifacts.tar && ssh target@dev /tmp/ci/app_test
```
- Under qemu-user, skip timing-sensitive and device-dependent tests by label; a flaky emulated test is worse than no test.
- Strip and package with target tools (`<triplet>-strip`), never host `strip`, which corrupts foreign binaries.

## Rules
- Never run a target binary on the build host without emulation or a device; an "it segfaults, must be the code" hour is a misconfigured host run.
- Never let host `/usr/include` or host pkg-config leak into a target compile; verify the include search order once per toolchain.
- Never mix ABIs inside one link (`eabi` with `eabihf`, two API levels, two libcs); the triplet appears in every artifact name.
- Never hardcode absolute library paths to work around a missing sysroot entry; fix the sysroot or vendor the library → cpp-dependency-management.
- Prefer distribution-packaged cross toolchains and sysroots over hand-assembled ones; record the exact package versions or SDK hash.
- Prefer compiling-only CI for targets with no trustworthy runner, and keep sanitizers and coverage on the native job.

## Done when
- A clean build from an empty build directory produces binaries whose `file` output matches the intended triplet, including float ABI and API level.
- Every `NEEDED` entry from `readelf -d` resolves inside the recorded sysroot, and the sysroot's source and version or hash are written down.
- Host-side tools (code generators) run as build-machine binaries; no target binary is executed natively anywhere in the pipeline.
- The test command for each target either passes under qemu-user or on a device, and skipped-by-label tests are listed with their reason.
- The CI matrix lists one job per triplet with the toolchain package or SDK pinned.
