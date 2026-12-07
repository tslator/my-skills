---
name: cpp-embedded-linux-integration
description: Use when integrating C++ applications and libraries into embedded Linux systems. Covers Yocto and Buildroot recipes and layers, SDK-based development, cross-toolchain alignment, image-size and runtime-library constraints, deployment to target, board bring-up testing. Not for bare-metal firmware work (see cpp-embedded-project-setup), cross-compilation mechanics (see cpp-cross-compilation), service integration (see cpp-linux-services-and-diagnostics).
---

# Embedded Linux Integration

## Scope
In: getting C++ applications and libraries onto an embedded Linux image — choosing Yocto vs Buildroot, writing recipes/bbappends and layers, the SDK-based development loop, keeping the cross-toolchain and C++ runtime aligned with the image, image-size and runtime-library constraints, deployment to target, board bring-up testing.
Out (see other skills): bare-metal and RTOS firmware → cpp-embedded-project-setup; sysroot and toolchain-file mechanics → cpp-cross-compilation; systemd units, D-Bus, journald → cpp-linux-services-and-diagnostics; kernel-boundary contracts → cpp-kernel-interface-boundaries; device-node access mechanics → cpp-userspace-hardware-access; build-system syntax → cpp-cmake and cpp-meson-ninja; production feeds and rollback → cpp-release-and-deployment; pipeline layout → cpp-ci-cd.

## Workflow
1. **Pick the image builder** with the table below. If the vendor ships a BSP layer (most SoC vendors), Yocto is forced: building on the vendor layer is the only way to stay ABI-compatible with the vendor's image and drivers.
2. **Take the toolchain from the build system, never from elsewhere**: generate the SDK (`bitbake <image> -c populate_sdk` or `make sdk`) and use only that toolchain for C++ work. A mismatched prebuilt toolchain — different libc, `GLIBCXX` version, or default flags — is the top integration failure. Mechanics of sysroots → cpp-cross-compilation.
3. **Develop out-of-tree against the SDK**: build the app with the SDK's CMake toolchain file, copy the binary to the board, iterate fast. The recipe is the deliverable, not the development loop; never run a full image build per code change.
4. **Package the app** as a recipe (own layer) or Buildroot package once it builds cleanly: `DEPENDS` for build deps, `RDEPENDS` for runtime libraries. Never edit vendor recipes in place — add a `.bbappend` or a Buildroot override in your own layer.
5. **Fix the runtime-library policy**: the image decides libc (glibc vs musl) and C++ runtime (libstdc++ vs libc++); the app inherits both, never overrides per-app. Record the C++ standard floor from the SDK's GCC version; exceptions/RTTI disable is an image-wide decision → cpp-resource-constrained-programming.
6. **Enforce the image-size budget**: measure binary plus unique shared libraries against the partition budget before shipping; prefer shared libraries already in the image over statically linking a second copy of everything.
7. **Choose the deploy path**: direct copy is acceptable during bring-up; production deploys as packages from the build system's package feed → cpp-release-and-deployment. Service units and logging → cpp-linux-services-and-diagnostics.
8. **Board bring-up test**: run the checklist below on real hardware before declaring integration done; automate it as a harness → cpp-integration-testing.
9. **Verify**: a clean image build including your recipe yields a rootfs where `ldd` on your binary resolves entirely inside the target, and no vendor file was modified.

## Yocto vs Buildroot
| Signal | Pick |
|---|---|
| Vendor ships a BSP layer (most ARM SoCs) | Yocto — build on the vendor layer |
| Long product life, custom distro features, many layers | Yocto |
| Single simple board, small team, menuconfig-style config is enough | Buildroot |
| Need an SDK that matches the image exactly | Either; Yocto's `populate_sdk` is the more mature path |

## SDK-based development loop
```sh
# Yocto: SDK built from the same configuration as the image
bitbake my-image -c populate_sdk
./my-sdk-installer.sh --install-dir /opt/my-sdk
source /opt/my-sdk/environment-setup-armv8a-poky-linux
cmake -S . -B build-sdk && cmake --build build-sdk   # CC/CXX/toolchain file come from the environment
scp build-sdk/myapp root@<board>:/usr/bin/

# Buildroot equivalent
make sdk    # yields host-<triplet>.sh; source its environment-setup the same way
```
Rebuild the SDK whenever the image or distro configuration changes; a stale SDK is the second-most-common failure after a foreign toolchain.

## Recipe skeleton (Yocto)
```bitbake
SUMMARY = "My C++ application"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=..."
SRC_URI = "git://git.example.com/myapp.git;protocol=https;branch=main"
SRCREV  = "0123456789abcdef0123456789abcdef01234567"

inherit cmake                      # inherit meson for Meson projects -> cpp-meson-ninja
DEPENDS          = "fmt spdlog"    # build-time providers in the sysroot
RDEPENDS:${PN}   = "libfmt"        # runtime libraries present in the image
EXTRA_OECMAKE    = "-DCMAKE_BUILD_TYPE=Release"
```
Buildroot equivalent: `package/myapp/myapp.mk` with `MYAPP_VERSION`, `MYAPP_SITE`, `MYAPP_DEPENDENCIES = fmt`. Bump `SRCREV`/`_VERSION` in the recipe; never build from an uncommitted local tree.

## Toolchain and runtime-library alignment
| Constraint | Who decides it | Mismatch symptom |
|---|---|---|
| libc (glibc vs musl) | `TCLIBC` / Buildroot toolchain config | `GLIBC_x.y not found` at launch |
| libstdc++ vs libc++ | distro feature / toolchain config | missing `GLIBCXX_*` / `CXXABI_*` symbol at load |
| C++ standard floor | SDK GCC version | code compiles on your host, fails in the recipe build |
| `-fPIC` | Yocto forces it for hardening | text relocation errors only in the recipe build |

Prove alignment on the target: `ldd` resolves every line inside the rootfs, and `readelf -p .comment` names the SDK compiler.

## Image-size and bring-up gates
Size levers, in order of preference: reuse shared libraries already in the image → `-ffunction-sections -Wl,--gc-sections` → `-Os` → exceptions/RTTI off → drop C++ features → cpp-resource-constrained-programming. Never ship debug symbols in the image; keep them beside the deploy directory for cpp-debugging-and-profiling.

| Bring-up check | Command on target | Pass criterion |
|---|---|---|
| Launches | `myapp --version` | exit 0, no loader errors |
| Libraries resolve | `ldd /usr/bin/myapp` | every line inside the rootfs |
| ABI provenance | `readelf -p .comment /usr/bin/myapp` | compiler matches the SDK |
| Cold boot | reboot, then service status → cpp-linux-services-and-diagnostics | starts with no manual step |
| Storage budget | `df /` | free space ≥ budget after install |

## Rules
- Never use a prebuilt toolchain that did not come from the image build system; the SDK and the image must be generated from the same configuration.
- Never edit vendor recipes, vendor layers, or the Buildroot tree in place; add a bbappend or your own layer/package directory.
- Never let a single application choose libc, C++ runtime, exceptions, or RTTI; those are image-wide decisions recorded once.
- Never statically link a second copy of a library the image already provides unless the size table justifies it in writing.
- Never declare integration complete from QEMU alone; the bring-up checklist must run on real hardware.
- Prefer iterating against the SDK and treating the recipe as packaging; a full image build per code change wastes hours and hides recipe errors.

## Done when
- A recipe (`.bb` or `.mk`) pinned by commit exists in your own layer or package directory, and `git status` in the vendor layer is clean.
- A clean image build including the recipe yields a rootfs where `ldd` on the app resolves every dependency inside the target.
- The README names the SDK installer, the exact `source environment-setup-...` line, and one build command that reproduces the binary.
- The image-size budget is recorded and the measured binary plus unique-library size fits it.
- The bring-up checklist output from real hardware is saved, including the cold-boot check.
