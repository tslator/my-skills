---
name: c-kernel-power-management-clocks
description: Use when implementing kernel power management. Covers system suspend and resume callbacks, runtime PM usage counts and autosuspend, device tree clock and regulator handling, clock prepare and enable rules, wakeup sources, avoiding leaks that block deep sleep. Not for MCU low-power modes (see c-low-power-design), realtime latency (see c-linux-realtime), driver binding (see c-kernel-platform-drivers).
---

# Kernel Power Management and Clocks

## Scope
In: system suspend/resume, runtime PM (usage counts, autosuspend), clock and regulator
handling from DT, prepare/enable rules, wakeup sources, diagnosing sleep-blockers.
Out (see other skills): MCU sleep modes → c-low-power-design, scheduling latency →
c-linux-realtime, DT binding authoring → c-kernel-platform-drivers, IRQ teardown →
c-kernel-interrupts-and-deferred-work, bus-specific PM hooks → c-kernel-bus-drivers.

## Workflow
1. **Declare the device's power model first**: can it wake the system? can it be powered
   off while idle (runtime PM)? what clocks does it truly need active? Write it down in
   the driver header — the callbacks follow mechanically.
2. **Use dev_pm_ for clocks/regulators** (`devm_clk_get`, `clk_prepare_enable`,
   `devm_regulator_get`, `regulator_enable`) with the DT names → c-kernel-platform-drivers;
   never hardcode clock IDs that belong in firmware.
3. **Adopt runtime PM early**: `pm_runtime_enable` + `pm_runtime_get_noresume` in probe,
   `pm_runtime_get_sync`/`pm_runtime_put` around real use, `pm_runtime_set_autosuspend_delay`
   + `use_autosuspend` for chatty devices. A driver without runtime PM keeps the SoC awake
   forever.
4. **Wire suspend/resume with the modern helpers** (`SET_SYSTEM_SLEEP_PM_OPS` with
   `pm_runtime_force_suspend/resume` when runtime PM already models power-off) instead of
   hand-rolled suspend paths.
5. **Mark wakeups explicitly**: `device_init_wakeup(dev, true)` + `enable_irq_wake` on the
   wake path only; everything else must not claim wakeup.
6. **Verify with the numbers**: `/sys/power/suspend_stats`, `/sys/kernel/debug/clock/...`,
   and the current-draw or `sleep_blocked` measurement before/after → the deep-sleep delta
   is the acceptance test.

## Clocks and regulators
- Two-phase clock API: `clk_prepare_enable` = prepare (may sleep, locks PLLs) + enable
  (atomic-safe); in IRQ paths use a clock already enabled or `clk_enable` alone — never
  `clk_prepare` in atomic context → c-kernel-synchronization.
- `devm_clk_get_optional(dev, "bb")` for maybe-present clocks; missing required clocks
  return `-EPROBE_DEFER` until the provider binds → c-kernel-platform-drivers.
- Regulators: `regulator_enable` may sleep and may take milliseconds (ramps); batch with
  `regulator_bulk_*` for multi-rail devices and check `regulator_is_enabled` only for
  debugging, never as control flow.
- Clock rates: `clk_set_rate` before enable where the datasheet requires it; read back with
  `clk_get_rate` and reject impossible rates at probe, not at first use.

## Runtime PM pattern
```c
pm_runtime_enable(dev);
pm_runtime_set_active(dev);                    /* hw is on after probe */
pm_runtime_use_autosuspend(dev);
pm_runtime_set_autosuspend_delay(dev, 500);    /* ms of idle before power-down */

/* open/use path */
pm_runtime_get_sync(dev);                      /* returns <0 on failure: check it */
...hardware access...
pm_runtime_mark_last_busy(dev);
pm_runtime_put_autosuspend(dev);

/* remove path */
pm_runtime_disable(dev);
pm_runtime_put_noidle(dev);                    /* balance the get_noresume */
```
- Usage count must balance: every `get_sync` a `put`; `rpm_resume` failures still need the
  put (`pm_runtime_put_sync` after checking).
- The suspend callback you register (`SET_RUNTIME_PM_OPS`) is where clocks/regulators go
  off and the device enters its low-power state; resume reverses it — keep them exact
  mirrors → c-kernel-interrupts-and-deferred-work for quiescing work first.
- Autosuspend delay: shorter saves power, longer avoids wake storms; measure with
  `/sys/devices/.../power/runtime_status` and wake counts.

## System suspend/resume
- `SET_SYSTEM_SLEEP_PM_OPS()` with `pm_runtime_force_suspend`/`pm_runtime_force_resume`
  reuses the runtime path — the correct default for most devices.
- Wakeup sources: `device_init_wakeup` in probe when the hardware can signal wake; pair
  with `enable_irq_wake`/`disable_irq_wake` symmetrically around suspend →
  c-kernel-interrupts-and-deferred-work.
- Anything that must not run during suspend (timers polling hardware, workqueues without
  `WQ_FREEZABLE`) wakes the CPU or touches powered-off blocks — freeze-aware work or stop
  it in suspend.
- Test with `echo mem > /sys/power/state` and `pm_test` (`/sys/power/pm_test`) for
  suspend-fail/ resume-early paths.

## Diagnosing sleep blockers
- `cat /sys/kernel/debug/clock/summary` (or `clk_summary`) shows unexpected enabled clocks
  and their owners; `regulators` debugfs the rail counterpart.
- `/sys/power/suspend_stats/fail|failed_freeze` plus `pm_pr_dbg` identify the offending
  driver; `grep . /sys/bus/platform/devices/*/*/power/wakeup` finds bogus wakeup claims.
- A "suspiciously high" `wake_time` in suspend_stats usually means a resume path
  re-enabling everything instead of restoring state.

## Rules
- Never leave a clock or regulator enabled that probe turned on but remove/suspend does
  not turn off — count them like memory.
- Never call `clk_prepare` or `regulator_enable` from atomic context.
- Never claim wakeup capability the hardware cannot deliver.
- Never hand-roll suspend/resume when runtime PM already models the device's off state.
- Always balance every runtime-PM get with a put on every path, including errors.
- Always measure before/after current draw or sleep-state residency; "it boots" is not a
  power result.

## Done when
- `clk_summary` and regulator debugfs show the device's clocks/rails off when idle.
- Runtime status reaches `suspended` after the autosuspend delay during idle (`runtime_status`).
- `echo mem > /sys/power/state` round-trips with the device functional after resume and
  `suspend_stats` shows no new failures.
- `pm_test` levels (freeze, suspend, suspend_late) pass on the target.
- Measured sleep current (or platform sleep-state residency) improved by the expected
  margin.
