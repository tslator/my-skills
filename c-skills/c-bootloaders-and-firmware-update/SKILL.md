---
name: c-bootloaders-and-firmware-update
description: Use when designing bootloaders and field updates. Covers memory partitioning and vector table relocation, image headers and metadata, signature and integrity verification, dual-slot update with rollback, delta updates, recovery and failsafe, secure boot anchors, update testing strategy. Not for cryptographic library calls (see c-crypto-usage), flash wear management (see c-nvm-and-storage-embedded), release versioning policy (see c-release-and-versioning).
---

# Bootloaders and Firmware Update

## Scope
In: flash partitioning, vector table relocation, image headers/metadata, signature and
integrity checks, dual-slot update with rollback, delta updates, recovery/failsafe,
secure boot anchors, update testing strategy.
Out (see other skills): crypto primitives and key handling → c-crypto-usage, data-store
wear and journals → c-nvm-and-storage-embedded, version numbering and release policy →
c-release-and-versioning, linker mechanics → c-embedded-project-setup.

## Workflow
1. **Partition flash before writing any bootloader code**: bootloader (locked), slot A,
  slot B, shared settings/counter region, reserve spare. Sizes from the size report plus
  growth headroom → c-memory-constrained-programming; changing a partition map after
  devices ship is the worst possible refactor.
2. **Define the image format once**: header (magic, hw id, version, size, entry, flags) +
  payload + signature trailer. Every rule in the header exists to reject a wrong or
  corrupt image *before* jumping: wrong hardware, wrong slot state, bad signature, bad
  CRC — each check is a field brick you prevented.
3. **Pick the update scheme by risk**: dual-slot copy-in-back (download to B, verify,
  swap marker, boot B) is the default — the running image is never touched during
  download. Delta updates (BSDiff/hdiffz) only when the radio cost dominates and you
  will build and test the patch pipeline seriously → c-constrained-network-protocols for
  the transport.
4. **Make rollback automatic, not optional**: boot counter + "image good" confirmation
  from the app; N failed boots → mark slot bad → boot the other slot. The device must be
  unbrickable by a bad image, by design and by test.
5. **Anchor trust at boot**: verify slot A's signature in the bootloader before jumping
  (secure boot); monotonic anti-rollback counter in one-time-programmable or redundant
  storage → c-crypto-usage for primitives and key storage, c-nvm-and-storage-embedded
  for the counter's storage pattern.
6. **Verify the whole pipeline in CI-on-hardware**: build → sign → package → update a
  real board over the production transport → power-cut mid-flash at random offsets →
  device must boot a valid image every time → c-embedded-testing.

## Partitioning and boot flow
```
[bootloader 32k, locked] [slot A] [slot B] [settings/counter 8k]
bootloader: init → read slot state → verify image → relocate vectors → jump
app:        VTOR = slot base + vector offset; first task confirms "image good"
```
- Vector table relocation: set `SCB->VTOR` to the app's vector table before enabling any
  interrupt in the app, or a stray IRQ executes bootloader code → c-microcontroller-fundamentals.
- The bootloader stays minimal: no protocol stack beyond what update-recovery needs, no
  features, no growth — every byte and bug there is permanent (it cannot update itself
  safely).
- Enter-the-bootloader policy: timeout on "app requested update" flag, or app-invalid, or
  a factory recovery mode (button/short-time window). Never require a human at the
  device for a normal update.
- Flash protection: lock the bootloader region (RDP/WRP fuses) — and rehearse the
  unlock/reship path before you need it → c-embedded-project-setup for factory flow.

## Image validation and trust
- Check order matters: size/alignment → hardware id → version/anti-rollback → signature
  (over header + payload) → payload CRC. Cheap checks first; the signature covers
  everything the boot decision reads.
- Signature: Ed25519 or ECDSA-P256 over the image; public key(s) burned or in locked
  flash; support key rotation via a signed key-wrap (one key can install the next) —
  a burned unverifiable key is a one-company-outage waiting → c-crypto-usage.
- Hash-only (CRC) without signature is acceptable only when the transport is
  authenticated end-to-end; write that decision down as a threat-model choice →
  c-secure-coding.
- Anti-rollback: monotonic counter incremented on successful boot; an image with a lower
  security version than the counter is refused — this is what makes downgraded
  vulnerabilities unpatchable-by-accident.

## Update, swap, and rollback mechanics
- Download to the inactive slot with streaming verification (hash as bytes arrive —
  reject early, don't store 200 KB of garbage on a bad link) → c-constrained-network-protocols.
- Commit = one atomic write of the slot-state record (seq + CRC, double-buffered →
  c-nvm-and-storage-embedded): state transitions are `IDLE → DOWNLOADING → CANDIDATE →
  ACTIVE`, and every power-cut lands in a recoverable state.
- Boot confirmation: app sets "good" after its own self-checks pass (sensors respond,
  radio joins); bootloader's boot-countdown otherwise reverts → the rollback path must
  be tested by shipping a deliberately bad image.
- Delta updates: patch applied to a *copy* (B = patch(A)), base image hash verified
  before patching, output verified before commit — a delta pipeline without a full-image
  fallback is a bricking machine.
- Power behavior during flash writes: erase stalls and brownout risk peak here —
  supervise supply (PVD/brown-out interrupt) and refuse to start a commit on low battery
  → c-low-power-design, c-microcontroller-fundamentals.

## Recovery and failsafe
- Watchdog covers the bootloader too: a hung verify loop must reset back into recovery,
  not hang forever before the app's watchdog exists.
- Recovery mode = bootloader serves a minimal update path (e.g., USB CDC or serial YMODEM)
  so a bricked-by-bad-image device is repairable in the field with a cable →
  c-embedded-usb, c-embedded-fieldbus-serial.
- Settings survive updates by contract: migration code keyed to the image version runs
  once on first boot of a new version; untested migrations are the #1 post-update
  support ticket → c-nvm-and-storage-embedded.

## Rules
- Never modify the slot you are booting from during an update; dual-slot or stop.
- Never jump to an image that has not passed signature + hw-id + size checks in order.
- Never make "image good" a manual step; automatic confirmation or the device is one bad
  image from a truck roll.
- Never ship a partition map without spare room and a rehearse-able protection unlock.
- Always power-cut-test the full update pipeline at random offsets (HIL rig) →
  c-embedded-testing.
- Always test the downgrade path is refused and the migration path is exercised.

## Done when
- Partition map documented and locked; bootloader region write-protected on production
  fuse settings.
- Power-cut injection at every stage (download, commit, first boot) always lands on a
  bootable slot; zero manual recovery needed in the test suite.
- Bad-image test: device rejects it, rolls back, and reports why (diagnostics →
  c-embedded-debugging).
- Signature verification + anti-rollback demonstrated; key-rotation procedure documented
  and rehearsed → c-crypto-usage.
- CI HIL job runs the real update transport end-to-end on hardware per release →
  c-embedded-testing, c-ci-cd.
