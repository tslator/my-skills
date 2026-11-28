---
name: c-kernel-testing
description: Use when testing kernel code. Covers KUnit suites and assertions, kselftest layout and userspace drivers of tests, running under QEMU, mdev and dummy devices, kmemleak and KCSAN in test runs, coverage for kernel patches. Not for userspace unit tests (see c-unit-testing), hardware-in-the-loop rigs (see c-embedded-testing), module build plumbing (see c-kernel-module-basics).
---

# Kernel Testing

## Scope
In: KUnit suites and assertions, kselftest layout, QEMU test rigs, dummy/mdev devices,
debug-config-driven testing (kmemleak, KCSAN, KASAN), coverage for patches.
Out (see other skills): userspace test design → c-unit-testing, HIL rigs →
c-embedded-testing, module Makefiles → c-kernel-module-basics, oops reading →
c-kernel-debugging-tracing, CI pipeline shape → c-ci-cd.

## Workflow
1. **Match the tool to the code**: pure logic (parsers, math, state machines) → KUnit,
   runs in-tree or under `--arch=` without hardware; interface behavior (sysfs, ioctls,
   netlink, proc) → kselftest, a userspace program driving the kernel; both belong with
   the patch → c-kernel-contribution-workflow.
2. **Make the code testable before testing it**: separate logic from MMIO/IRQ so a KUnit
   suite can call the pure functions; where the hardware is unavoidable, register a dummy
   device or an mdev so the driver binds without silicon.
3. **Build a QEMU rig once**: kernel + initramfs (buildroot) + your modules; boot with
   `qemu-system-x86_64 -kernel arch/x86/boot/bzImage -initramfs rootfs.cpio -append
   "console=ttyS0 kunit.filter_out=error kunit.enable=1"` and run KUnit at boot.
4. **Run every test boot with debug configs on**: `KUNIT`, `KASAN`, `DEBUG_ATOMIC_SLEEP`,
   `PROVE_LOCKING`, `KCSAN` for racing paths, `DEBUG_KMEMLEAK` for leak sweeps →
   c-kernel-synchronization.
5. **Automate**: `./tools/testing/kunit/kunit.py run --kunitconfig=...` locally and in CI →
   c-ci-cd; kselftests via `make -C tools/testing/selftests run_tests` or the target list.
6. **Verify**: the suite fails when you deliberately break the code under test (mutation
   spot-check) — a test that cannot fail is decoration.

## KUnit essentials
```c
#include <kunit/test.h>

static void parse_frame_ok(struct kunit *test)
{
    struct frame f;
    u8 buf[] = { 0x01, 0x02, 0x81 /*crc*/ };
    KUNIT_EXPECT_EQ(test, parse_frame(buf, sizeof buf, &f), 0);
    KUNIT_EXPECT_EQ(test, f.len, 2);
}

static struct kunit_case foo_test_cases[] = {
    KUNIT_CASE(parse_frame_ok),
    KUNIT_CASE(parse_frame_truncated),
    {}
};
static struct kunit_suite foo_test_suite = {
    .name = "foo",
    .init = foo_suite_init,          /* per-case fixture setup */
    .test_cases = foo_test_cases,
};
kunit_test_suite(foo_test_suite);
MODULE_IMPORT_NS(EXPORTED_FOR_KUNIT_TESTING);  /* for internal symbols */
```
- `KUNIT_EXPECT_*` continues after failure; `KUNIT_ASSERT_*` aborts the case — use ASSERT
  when continuing would be meaningless (NULL deref incoming).
- `kunit_add_action(test, cleanup, ptr)` gives per-test automatic cleanup — no manual
  teardown leaks between cases.
- `kunit.py run --dry-run` lists suites; `--json` output feeds CI annotations.

## kselftest layout
- One directory per subsystem under `tools/testing/selftests/<subsystem>/`; Makefile adds
  to `TEST_PROGS`/`TEST_GEN_PROGS`; the program exits 0/1 (TAP-friendly) and prints
  `ok`/`not ok` lines.
- Drive real interfaces: bind a socket, read sysfs, hit the ioctl — and assert on errno,
  not just success. `kselftest.h` helpers handle TAP and skip semantics (`ktap_test_skip`
  when a prerequisite is absent).
- Kernel-side dummy for driver tests: `mdev` (vfio-mdev) or a platform device created by
  a test module (`platform_device_register_simple`) so bind/unbind paths get covered
  without hardware → c-kernel-platform-drivers.

## Debug configs as test infrastructure
| Config | Catches | Cost |
|---|---|---|
| `KASAN` | UAF, OOB (heap/stack) | 2-3× slowdown |
| `KCSAN` | data races | significant; dedicated runs |
| `PROVE_LOCKING` | lock order, sleep-in-atomic | boot-time heavy |
| `DEBUG_KMEMLEAK` | unreferenced kernel memory | low; report via debugfs |
| `DEBUG_OBJECTS` | timer/work/rb misuse after free | moderate |
| `KUNIT_ALL_TESTS` | run all suites at boot | boot time |

- Leak sweeps: boot, exercise the driver (bind/unbind ×N), then
  `echo scan > /sys/kernel/debug/kmemleak; cat .../kmemleak` must be empty →
  c-kernel-debugging-tracing.
- Coverage for a patch: `CONFIG_GCOV_KERNEL` + `lcov` against the touched files; report
  the delta, not the whole-kernel number.

## Rules
- Never ship a kernel patch with logic changes and no KUnit/kselftest coverage.
- Never test only the happy path: truncated input, wrong size, and EEXIST paths are where
  kernel bugs live → c-secure-coding.
- Never let a kselftest fail the farm for a missing optional feature — skip explicitly.
- Never test driver behavior by reading dmesg strings when a sysfs/netlink value exists.
- Always run the suite under KASAN + PROVE_LOCKING before declaring "tests pass".
- Always keep tests in-tree with the code they cover (same commit or same series).

## Done when
- `kunit.py run` passes for the subsystem's suites and the new suite fails when the fix is
  reverted (verified once).
- kselftests run in the QEMU rig and in CI with TAP output collected.
- A kmemleak scan after a bind/unbind stress loop is empty; KCSAN run on racing paths is
  clean.
- Coverage delta for the patch's files is reported in the CI log.
- The whole debug-config boot completes without lockdep/KASAN warnings.
