---
name: c-embedded-linux-integration
description: Use when shipping a C application on an embedded Linux board. Covers Yocto and Buildroot layer and recipe authoring, cross toolchain alignment with the image, systemd service installation, device tree and kernel config coordination, container-free deployment, image boot smoke testing. Not for generic cross-compilation mechanics (see c-cross-compilation), host service design (see c-system-services), kernel driver work (see c-kernel-platform-drivers).
---

# Embedded Linux Integration

## Scope
In: Yocto/Buildroot layers and recipes, aligning the cross toolchain with the image,
systemd service installation, device tree and kernel config coordination, container-free
deployment, image boot smoke testing.
Out (see other skills): generic toolchain/sysroot mechanics → c-cross-compilation,
service design on hosts → c-system-services, writing kernel drivers →
c-kernel-platform-drivers, MCU firmware side → c-embedded-project-setup, userspace
device I/O details → c-device-access-userspace.

## Workflow
1. **Pick the build system by team size and customization depth**: Buildroot for simple
  single-image products (fast to learn, make-based), Yocto/BitBake for layered products
  with many packages, multiple machines, or long-term maintenance. Record the choice and
  the distro (e.g., Poky + BSP layer) in the repo README.
2. **Build the image first, then develop against its sysroot**: the image's toolchain and
   sysroot are the truth; a hand-downloaded toolchain that drifts from the image is the
   classic "works on my build machine" source → c-cross-compilation. With Yocto use
   `bitbake -c devshell` or an SDK (`bitbake <image> -c populate_sdk`); with Buildroot
   use `output/host/` directly.
3. **Package the C application as a recipe/bundle, not a copied binary**: one `.bb` or
   `.mk` that fetches source (git tag), builds with the project's own build system,
   installs files, and declares dependencies — so upgrades are rebuilds, not scp.
4. **Wire runtime behavior in the image**: systemd unit (or a busybox init script where
   systemd is too heavy) installed by the recipe, not by post-install scripts →
   c-system-services for the unit design itself; journal and diagnostics wiring →
   c-logging-and-diagnostics.
5. **Coordinate hardware description in one place**: device tree changes and kernel
   config live in the BSP layer/defconfig fragments; the application recipe must not
   patch the kernel — if it needs a kernel change, that is a separate, reviewable
   change → c-kernel-platform-drivers for driver work, c-kernel-build-and-configuration
   for config mechanics.
6. **Verify by boot smoke test, automated**: boot the image in QEMU (where the machine
   supports it) or on a board in the HIL rig, assert: boots to login/systemd target,
   the app service is active, its device nodes exist, version string matches the build →
   c-embedded-testing.

## Yocto essentials
```bitbake
# recipes-app/myapp/myapp_git.bb
SUMMARY = "Product data collector"
LICENSE = "MIT"; LIC_FILES_CHKSUM = "file://LICENSE;md5=..."
SRC_URI = "git://git.example.com/myapp.git;protocol=https;branch=main"
SRCREV = "v1.4.2 tag or sha"
DEPENDS = "libgpiod openssl"
inherit systemd
SYSTEMD_SERVICE:${PN} = "myapp.service"
FILES:${PN} += "${systemd_unitdir}/system/myapp.service"
```
- Layers: one product layer (`meta-product`) with `conf/multiconfig` or machine confs
  per board; keep vendor BSP layers pinned to their tested commit — BSP drift is the #1
  "image stopped booting" cause.
- `bbappend` for changing upstream recipes (pin a version, patch a bug) rather than
  copying them; patches carry `Upstream-Status:` tags so they can be dropped later.
- Reproducibility: pin `SRCREV` to tags/sha (never `AUTOREV` in release builds), record
  `buildhistory` diffs per release; strip debug tools and `debug-tweaks` for production.

## Buildroot essentials
- `make menuconfig` → save `defconfig` in the board directory (`board/<name>/defconfig`
  + `board/<name>/rootfs_overlay/` for files); the defconfig + overlay is the whole
  build contract.
- Custom packages: `package/myapp/Config.in` + `myapp.mk` with `_SITE`, `_VERSION`,
  `_SITE_METHOD = git`, `_DEPENDENCIES`; autotools/cmake generic infrastructure handles
  the build — do not hand-roll cross flags here → c-cross-compilation.
- Rootfs overlays are for small static bits (a udev rule, a config default); anything
  compiled belongs in a package, or upgrades will fight the overlay.
- `make sdk` gives the matching external toolchain for developer machines and CI.

## Service and deployment wiring
- systemd unit installed by the recipe: `Type=notify` (or `ExecStartPre` readiness
  check), `Restart=on-failure` with a start-limit tuned for the hardware, hardening
  where the app allows it → c-system-services for the unit content.
- Journal logging from the app (stderr is fine; journald collects) with rate limits;
  persist the journal only if the storage budget allows → c-nvm-and-storage-embedded
  for flash wear concerns.
- Container-free deployment story: full image (A/B bootloader such as RAUC or SWU) or
  package-level (opkg/dnf) — pick one; OTA needs power-cut-safe A/B or journaling, the
  same commit-point discipline as firmware → c-bootloaders-and-firmware-update.

## Device tree and kernel coordination
- Device tree overlays (where the platform supports them, e.g., Raspberry Pi
  `dtoverlay=`) for product hardware add-ons; keep overlay sources in the product layer
  with a one-line comment per node explaining which app depends on it.
- Kernel config: fragments in the BSP (`CONFIG_GPIO_SYSFS=y` style deltas), never a
  wholesale copied defconfig; every enabled option traces to a feature the app uses →
  c-kernel-build-and-configuration.
- Userspace contract: the app opens `/dev/...` or libgpiod lines the DT enables; when
  the node is missing, that is an image bug — the boot smoke test asserts the contract
  → c-device-access-userspace.

## Rules
- Never develop against a toolchain that is not the image's (SDK/sysroot only) →
  c-cross-compilation.
- Never patch the kernel from an application recipe; kernel changes are their own
  reviewable layer change.
- Never ship `debug-tweaks`/root-without-password images; production images get a
  release checklist → c-secure-coding.
- Never `AUTOREV` or floating tags in a release build; pin everything and diff
  buildhistory per release.
- Always boot-smoke-test every image artifact automatically (QEMU or HIL) before it is
  marked releasable → c-embedded-testing.
- Always keep the whole image build reproducible from a clean clone + one command.

## Done when
- Clean clone + one documented command builds a bootable image (and an SDK) from pinned
  sources.
- The app installs as a systemd service from the package, survives reboot, and its
  device-node contract passes the smoke test.
- Boot smoke test runs automatically per image build with pass/fail artifacts stored.
- Update/rollback path rehearsed on hardware; power-cut during update recovers →
  c-bootloaders-and-firmware-update.
- buildhistory/manifest archived per release; version provenance traceable to git tags →
  c-release-and-versioning.
