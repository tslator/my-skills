---
name: c-nvm-and-storage-embedded
description: Use when persisting data on embedded flash. Covers EEPROM emulation and FRAM characteristics, page erase and wear limits, wear leveling and wear leveling files, power-loss-safe atomic writes and journals, littlefs and vendor NVM APIs, bad-block handling, retention and margin testing. Not for hosted file IO (see c-file-and-stream-io), firmware image layout (see c-bootloaders-and-firmware-update), kernel block layer work (out of scope for v1).
---

# NVM and Storage for Embedded

## Scope
In: EEPROM emulation, FRAM/EEPROM characteristics, page/sector erase and wear limits,
wear leveling, power-loss-safe atomic writes and journals, littlefs and vendor NVM APIs,
bad-block handling, retention and margin testing.
Out (see other skills): hosted file IO → c-file-and-stream-io, firmware slots and image
format → c-bootloaders-and-firmware-update, flash driver mechanics at register level →
c-peripheral-drivers, error logging conventions → c-logging-and-diagnostics.

## Workflow
1. **Characterize the medium first**: internal flash (page erase, ~100k cycles, ms-scale
   erase that stalls the CPU), external SPI NOR (sector/block erase, erase-before-write),
   I2C EEPROM (byte-writable, ~1M cycles, page-write limits), FRAM (effectively unlimited
   writes, ns-scale, but capacity and cost). The write pattern you choose follows from the
   datasheet table, not preference.
2. **Define the durability contract per dataset**: which values must survive any power cut
   mid-write (config, calibration, counters), which are expendable (caches, logs). Only
   the first group pays the cost of atomic-write machinery.
3. **Use a filesystem or NVM layer rather than raw flash when the data set is structured**:
   littlefs on SPI flash (power-loss safe by design, wear leveling built in), vendor
   emulation layers (emEeprom, DataFlash) for small key-value sets → c-peripheral-drivers
   for the raw driver underneath.
4. **For raw-flash key-value stores, implement atomic write = double-buffer + seq + CRC**:
   write the new record in the other slot with an incremented sequence number and CRC,
   then mark it valid last; power-cut analysis is "which of the two records is complete",
   always answerable.
5. **Budget wear explicitly**: writes/day × cycles × years vs the medium's endurance →
   pick leveling granularity (rotating slots, journal with GC) to spread it; log counters
   of erase cycles and surface them in diagnostics.
6. **Verify**: power-fault injection — kill power at every millisecond offset across a
   write (or a scripted relay/HIL rig), reboot, assert the store is always in a valid
   state and never older than the contract allows → c-embedded-testing,
   c-bootloaders-and-firmware-update for the same discipline on images.

## Medium characteristics that drive design
| Medium | Write unit | Erase | Endurance | Trap |
|---|---|---|---|---|
| Internal NOR flash | program word/page | page (kB), stalls bus | ~10k–100k | writing over non-erased bits silently ORs garbage |
| SPI NOR | page (256 B) | sector 4 kB | ~100k | WIP polling; writes during WIP are lost |
| I2C EEPROM | up to page (8–64 B) | none | ~1M | ACK-poll after write; partial page writes wrap |
| FRAM | any | none | ~1e12 | treat as battery-backed RAM, but still CRC critical records |
- Flash writes can only clear bits; a "write" without erase on dirty flash produces
  bit-ANDed corruption — the storage layer owns erase, callers never program blindly →
  c-peripheral-drivers.
- Internal-flash erase stalls code fetch on single-bank parts: a 20–100 ms erase =
  missed deadlines unless the caller is prepared → c-bare-metal-scheduling; consider
  doing erases only while idle or on external flash.

## Power-loss-safe patterns
- **Double-buffered record** (the workhorse): two slots, seq + CRC + valid marker;
  write-then-commit ordering; on boot pick the newer valid record. Erase the other slot
  lazily — never erase before the new record is committed.
- **Append journal/log**: records appended until the sector fills, then compact to the
  other sector (littlefs-style); gives wear spread and crash safety for high-frequency
  small writes (counters, event logs).
- Commit point rule: exactly one word flip (valid flag, seq increment in one-shot cells)
  makes a record durable; everything before it is rollback, after it is commit — write
  the analysis down per store.
- RAM-cached values with lazy flush are a data-loss decision, not a bug: mark which
  datasets may lag and by how long; flush-on-low-battery before power dies →
  c-low-power-design.

## littlefs and vendor layers
- littlefs: `LITTLEFS_PROG_SIZE/READ_SIZE` must match the flash driver's real granularity
  (mismatch = corruption that passes most tests); give it its own partition with a
  margin — full-flash behavior (GC thrash, ENOSPC paths) must be tested, not assumed.
- Configure `cache_size`/`read_size` for RAM budget → c-memory-constrained-programming;
  mount-time recovery is the crash story — test it by yanking power mid-commit.
- Vendor layers (STM32 Eeprom emulation, ESP NVS, Zephyr NVS/ZMS): read their wear
  model (some are slot-based double-buffer, some journaling); know the failure mode when
  the pool is exhausted — that is the bug you will see in the field.
- Bad blocks: NOR flash can develop them; on read failures mark the block bad, relocate,
  and count — a storage layer that never reports bad blocks never looks.

## Retention and margin testing
- Retention spec (e.g., 20 years @ 85 °C) is a bake test: elevated-temperature retention
  ovens on sample units, read-back CRC over the whole array — run once per flash part /
  board revision, not per unit.
- Margin reads: where the part supports it (external Vread or vendor command), read at
  reduced margin to find bits near failure; sample production units periodically.
- Track erase-cycle histograms per fleet sample; compare against the wear budget — if
  the distribution runs ahead of the model, change the write pattern before the field
  does it for you.

## Rules
- Never program flash without an erase the layer owns; never let callers assume erased.
- Never commit with more than one bit-flip as the durability point; document the commit
  word per store.
- Never erase the old record before the new one is committed (double-buffer rule).
- Never trust CRC-less records on flash "because reads rarely fail"; retention bites.
- Always budget wear (writes/day × endurance) and pick leveling granularity from it.
- Always run power-fault injection across every write path before shipping →
  c-embedded-testing.

## Done when
- Every persistent dataset has a documented durability contract and commit-point
  analysis; power-cut injection (every ms offset) passes on each write path.
- Wear budget table exists; erase-cycle counters exposed and sampled units within model.
- littlefs/vendor layer configured to the real flash geometry; full-flash and
  mount-recovery tests pass.
- Retention/margin sample test done for the flash part and stored with the board rev.
- Bad-block and ENOSPC paths demonstrated, not just coded.
