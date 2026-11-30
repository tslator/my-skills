---
name: c-kernel-module-basics
description: Use when building and loading out-of-tree kernel modules. Covers module entry and exit, Kbuild makefile lines, module parameters and licensing, symbol export and modversions, insmod and rmmod and dmesg workflow, coding style and checkpatch basics, in-tree versus out-of-tree choice. Not for kernel build configuration (see c-kernel-build-and-configuration), char device file operations (see c-kernel-char-devices), patch submission (see c-kernel-contribution-workflow).
---

# Kernel Module Basics

## Scope
In: module skeleton, Kbuild for out-of-tree modules, parameters, licensing, symbol
exporting, the load/unload/dmesg loop, coding style gates, in-tree vs out-of-tree choice.
Out (see other skills): configuring the kernel tree → c-kernel-build-and-configuration,
file_operations and ioctl → c-kernel-char-devices, submitting patches upstream →
c-kernel-contribution-workflow, cross toolchains → c-cross-compilation, device binding →
c-kernel-platform-drivers.

## Workflow
1. **Decide in-tree vs out-of-tree first**: out-of-tree for prototypes, vendor kernels, and
   CI experiments; anything meant to survive kernel upgrades upstream belongs in-tree with
   a subsystem maintainer → c-kernel-contribution-workflow. Out-of-tree is a fork by
   another name: every internal API you touch can break under you.
2. **Build against the installed kernel build tree**, never headers you copied:
   `make -C /lib/modules/$(uname -r)/build M=$PWD modules`.
3. **Write the minimal skeleton** below; add `MODULE_*` macros in every module from day
   one — `MODULE_LICENSE("GPL")` gates access to exported GPL-only symbols.
4. **Iterate with the load loop**: `make && sudo insmod ./foo.ko && dmesg | tail`, then
   `rmmod foo`. `dmesg -w` in a second terminal catches failures at load, not guesswork.
5. **Gate style before review**: `scripts/checkpatch.pl --strict --no-tree foo.c` (use `-f`
   instead of `--no-tree` for in-tree sources) must be clean → c-kernel-debugging-tracing for
   runtime diagnosis.
6. **Verify**: `lsmod | grep foo`, `modinfo foo.ko` shows license/description/params, and
   `rmmod` leaves no dmesg errors and no leaked objects (kmemleak if enabled).

## Skeleton and Kbuild
```c
// SPDX-License-Identifier: GPL-2.0
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/init.h>

static bool debug;
module_param(debug, bool, 0644);            /* visible under /sys/module/foo/parameters */
MODULE_PARM_DESC(debug, "enable debug logging");

static int __init foo_init(void)
{
    pr_info("foo: loaded (debug=%d)\n", debug);
    return 0;                               /* nonzero return = load refused */
}
static void __exit foo_exit(void)
{
    pr_info("foo: unloaded\n");
}
module_init(foo_init);
module_exit(foo_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("...");
MODULE_DESCRIPTION("example driver");
```
```make
obj-m += foo.o
KDIR ?= /lib/modules/$(shell uname -r)/build
all:
	make -C $(KDIR) M=$(PWD) modules
clean:
	make -C $(KDIR) M=$(PWD) clean
```
- `__init`/`__exit` mark code discardable after load (or unused if built-in); never call
  an `__init` function after init, and never mark a workqueue callback `__exit`.
- `module_param` on anything other than bool/short/int/charp is a smell; complex config
  belongs in a sysfs attribute owned by the device, not a module parameter.

## Symbols and versioning
- Only symbols marked `EXPORT_SYMBOL`/`EXPORT_SYMBOL_GPL` are linkable across modules;
  `grep -r EXPORT_SYMBOL` in the tree before assuming a helper exists.
- `modversions` (`CONFIG_MODVERSIONS`) checksums exported symbol signatures: a module built
  against kernel A refuses to load on kernel B when a struct it uses changed — that refusal
  is protecting you; rebuild, do not disable the check.
- Never patch a kallsyms symbol into existence or `kprobes` your way into a static
  function: that is a fork with extra steps.

## Style gates
- Tabs for indent (8 wide), 100-column soft limit, `snake_case` functions, no CamelCase,
  braces per Linux convention — `scripts/Lindent` reformats via GNU indent with kernel
  options, so review its diff before committing.
- `checkpatch.pl --strict` warnings are review fuel: fix the real ones, justify the noise
  in the commit message → c-kernel-contribution-workflow.
- `pr_info`/`pr_err`/`pr_debug` with a `MODULE_NAME` prefix, never `printk` bare →
  c-kernel-debugging-tracing.

## Rules
- Never ship a module without `MODULE_LICENSE("GPL")` unless the licensing situation is
  written down and reviewed.
- Never build against copied or stale kernel headers; always the matching build tree.
- Never call sleeping functions from a module's init if init may run in atomic context
  (early boot built-ins) — keep init simple.
- Never leave `EXPORT_SYMBOL` on internal helpers "for debugging"; unexport before merge.
- Always return a negative errno from init on failure; a leaked half-initialized module is
  worse than a refused load.
- Always run checkpatch before asking for review.

## Done when
- `make` builds warning-free with `W=1` and the module loads and unloads cleanly twice.
- `modinfo` shows license, description, and every parameter has a `MODULE_PARM_DESC`.
- `dmesg` after rmmod shows no warnings, no refcount complaints, no tainted flags you did
  not cause.
- checkpatch reports zero errors (warnings triaged with reasons).
- The in-tree vs out-of-tree decision is recorded with a one-line rationale in the README.
