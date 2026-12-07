---
name: cpp-firmware-lifecycle-and-power
description: Use when implementing initialization, shutdown, low-power transitions, and update integration in C++ firmware. Covers init and deinit ordering with static objects, sleep modes and wake sources, state persistence across sleep, update and recovery hooks, watchdog integration. Not for update packaging and signing (see cpp-reproducible-builds-and-supply-chain), RTOS task design (see cpp-rtos-integration), hardware wrappers (see cpp-hardware-abstraction).
---

# Firmware Lifecycle and Power Management

## Scope
In: init/deinit phase ordering for static objects, the no-dynamic-init rule, sleep-mode entry/exit sequences and wake-source lists, retention-versus-reset domain audits, watchdog integration, update and recovery hook contracts.
Out (see other skills): startup code and linker-script layout → cpp-embedded-project-setup, register-level peripheral wrappers → cpp-hardware-abstraction, ISR and DMA buffer mechanics → cpp-interrupts-and-dma, RTOS task and queue design → cpp-rtos-integration, update packaging and signing → cpp-reproducible-builds-and-supply-chain, worst-case timing bounds → cpp-real-time-execution, footprint budgets → cpp-resource-constrained-programming, verification strategy → cpp-embedded-verification.

## Workflow
1. **Map the lifecycle** before writing code: cold init, warm init (resume after sleep), run, shutdown. Every object must land in exactly one phase; anything you cannot place is a design gap, not a detail.
2. **Enforce no-dynamic-init**: every static object is constexpr-constructible with zero side effects and gets an explicit `init()`. Cross-translation-unit static initialization order is unspecified — a constructor that touches another module's object is a latent boot-order bug.
3. **Choose the ordering mechanism** from the table below. The order must be visible in one reviewable artifact, never scattered across constructors.
4. **Audit memory domains**: classify every global as retained or reset across each sleep mode. Retained data lives in a retention section guarded by a magic word; reset-domain data must be rebuilt by the warm-init path.
5. **Pick sleep modes per idle period** from the mode table; choose the shallowest mode that keeps every state the next wake needs. Enumerate wake sources explicitly — an unmasked wake source is a battery bug.
6. **Implement sleep entry as a fixed sequence**: quiesce → save → arm wake sources → enter → restore clocks → warm-init reset domains → resume. Code below.
7. **Integrate the watchdog**: only the supervisor feeds, and only when every required heartbeat is fresh; workers post heartbeats, they never feed. Arm the watchdog before services start.
8. **Design update and recovery hooks** as the bootloader contract: image-valid query, boot-attempt counter, confirm-or-rollback, recovery entry. The application implements hooks; it never writes or marks its own active slot.
9. **Verify**: every sleep/wake cycle and every watchdog or brownout reset ends in the run phase with consistent state; an update interrupted at any point leaves a bootable image.

## Init ordering and the no-dynamic-init rule
```cpp
struct Sensor {
  constexpr Sensor() noexcept {}        // no side effects — safe anywhere
  void init(const Clock&) noexcept;     // cold init, called from the phase table
  void warm_init() noexcept;            // after sleep: reset-domain state only
};

// main.cpp — the only place ordering is expressed
void firmware_cold_init() {
  power::init();         // 1. clocks, power domains, retention check
  drivers::init_all();   // 2. peripherals, dependency order
  services::init_all();  // 3. protocols, storage, watchdog start
  app::start();          // 4. normal operation
}
void firmware_shutdown() {           // exact reverse of init
  app::stop(); services::deinit_all(); drivers::deinit_all(); power::off();
}
```
| System size | Mechanism | Rule |
|---|---|---|
| ≤ ~15 modules | hand-written phase table in one file | the reviewer sees the whole order at once |
| many modules or libraries | linker-section registry with numeric priorities | number priorities in steps of 10; never depend on same-priority order |
| Data class | destroyed by | handling |
|---|---|---|
| retention-domain globals | deep sleep / shutdown | retention section + magic word + checksum; warm_init validates before trusting |
| reset-domain globals | every wake that resets the core | re-init in the warm path; reading one before warm_init is a bug |

## Sleep modes, wake sources, and the entry sequence
| Mode | Typical loss | Exit latency | Use when |
|---|---|---|---|
| idle / stop (WFI) | none, clocks gated | µs | waiting on an already-armed interrupt |
| standby / deep sleep | core, most SRAM, peripherals | ms | no scheduled work; resume looks like warm init |
| shutdown / VBAT | everything but backup domain | full boot | long idle; only RTC or backup-pin wake |

```cpp
bool try_sleep(SleepMode m) {
  if (!scheduler.quiesced()) return false;   // no DMA in flight (see cpp-interrupts-and-dma)
  retention::save();                         // copy reset-domain state that must survive
  power::arm_wake_sources(wakes_);           // explicit list; never "any interrupt"
  power::enter(m);
  power::restore_clocks();                   // first work after wake
  retention::restore();                      // re-init everything in reset domains
  drivers::warm_init_all();
  return true;
}
```

## Watchdog and update hooks
| Watchdog rule | Mechanism |
|---|---|
| feed condition | supervisor feeds iff all registered heartbeats are younger than their deadline |
| windowed timer | feeding too early is a violation, same as too late |
| never feed | in an ISR, in a driver, or from a task being monitored |
| pre-timeout | use the early-warning interrupt to dump diagnostics before reset |

| Update hook | Contract |
|---|---|
| `image_is_valid()` | checksum plus monotonic anti-rollback counter; never "flash is non-erased" |
| boot-attempt counter | incremented before jumping to the image, cleared only by `app_confirm()` after the app reaches a functional milestone |
| rollback | counter exceeds N → boot recovery image, set recovery flag, stop retrying |
| recovery entry | pending-update flag, failed-boot counter exhausted, or explicit user command — all three defined up front |

## Rules
- Never rely on dynamic initialization or constructor side effects; every static object is constexpr-constructed and explicitly initialized from the phase table.
- Never feed the watchdog anywhere but the supervisor; a feed inside an ISR hides exactly the hang the watchdog exists to catch.
- Never enter sleep with DMA in flight or with pending interrupts that must be serviced first.
- Never trust retention memory without a magic word and checksum; a brownout can leave a partially retained image.
- Never let the application write or mark its own update slot; go through the hooks so the bootloader keeps rollback authority.
- Prefer an explicit wake-source list per sleep mode over "any interrupt wakes the core".
- Prefer deinit in exact reverse init order; a module that cannot deinit cleanly is a defect to fix, not a step to skip.
- Prefer arming the watchdog before any service starts, so a service that hangs at boot is caught by hardware.

## Done when
- One artifact (phase table or registry) is the only place init order is expressed, and a grep finds no constructor with side effects outside constexpr construction.
- Every global is annotated retained or reset; a sleep/wake cycle with a state checksum passes, and warm_init rejects corrupted retention via magic word.
- Each sleep mode has a named wake-source list and measured current in that mode meets the battery budget.
- Blocking the main loop triggers a watchdog reset within the specified window, with the watchdog armed before services start.
- An update interrupted at every 1% boundary leaves a bootable image, and N failed boots roll back to recovery automatically.
