---
name: cpp-embedded-project-setup
description: Use when starting a C++ embedded project for a microcontroller target. Covers startup integration and linker script layout, board support and vendor HAL integration, toolchain and standard constraints, memory region planning, build reproducibility. Not for hosted desktop projects (see cpp-project-setup), register-level driver code (see cpp-hardware-abstraction), RTOS task design (see cpp-rtos-integration).
---

# C++ Embedded Project Setup

## Scope
In: microcontroller firmware project bring-up — startup and vector-table integration, linker-script section layout including `.data`/`.bss`/custom regions, vendor HAL and CMSIS integration, the C++ runtime feature policy decided at setup, memory region planning, and reproducible firmware builds.
Out (see other skills): register wrappers and peripheral code → cpp-hardware-abstraction, ISR and DMA mechanics → cpp-interrupts-and-dma, RTOS task design → cpp-rtos-integration, footprint budgeting beyond the setup policy → cpp-resource-constrained-programming, linker flag semantics → cpp-compiler-linker-usage, host project layout → cpp-project-setup, verification strategy → cpp-embedded-verification.

## Workflow
1. **Pin the target**: exact part number including silicon revision, clock tree, and the memory map taken from the reference manual, not from a demo board README. Record flash, SRAM, CCM/ITCM regions, and which peripherals' DMA can reach which regions.
2. **Pin the toolchain**: one compiler (arm-none-eabi-gcc or the vendor LLVM) at an exact version, declared in a toolchain file or pinned container image. A version bump changes codegen — treat it as a re-verification event → cpp-toolchain-management.
3. **Fix the C++ standard and runtime feature policy** from the table below before writing any code. The flags appear once in the build and match the table exactly; exceptions and RTTI are a deliberate opt-in, never a default.
4. **Integrate vendor HAL/CMSIS as a frozen dependency**: vendor sources live in `vendor/<hal>/`, compiled into their own static library target, never edited. Patches go through weak-symbol overrides or overlay files listed beside the vendor tree.
5. **Integrate startup and linker script**: use the vendor startup file (vector table, `Reset_Handler`, `.data` copy, `.bss` zero) unless it is provably broken. Wire the C++-specific sections: `.init_array` for dynamic initialization of statics, `.ARM.exidx`/`.ARM.extab` for unwinding data.
6. **Decide static-initialization policy**: either keep `.init_array` and run constructors before `main`, or discard it and forbid dynamically-initialized static objects. Mixed states are the classic silent-failure source; enforce the choice with a linker assertion (see snippet).
7. **Plan memory regions**: assign `.ccmram` (or equivalent fast/limited region) explicitly, size the stack from a measured high-water mark plus margin, and decide the heap: fixed-size pool, or no heap at all with `operator new` deleted → cpp-resource-constrained-programming.
8. **Make the build reproducible**: pinned toolchain, committed linker script, map file emitted every build and diffed on change; record flash size so an overflow fails the link, not the field.
9. **Verify**: fresh clone plus documented commands produces the ELF/BIN; startup reaches `main`; the map file shows every region where the plan says it is; `.init_array` is present or provably absent per step 6.

## C++ runtime feature policy at setup
| Feature | Default | Consequence of enabling |
|---|---|---|
| Exceptions | off (`-fno-exceptions`) | pulls in unwinder plus `.ARM.exidx`/`.ARM.extab` tables; every call site grows |
| RTTI | off (`-fno-rtti`) | `dynamic_cast`/`typeid` need type-info strings in flash |
| `new`/`delete` | deleted or routed to a fixed pool | implicit heap on a small heap fragments and fails at runtime, not link time |
| Thread-safe statics | off (`-fno-threadsafe-statics`) | guard variables and a lock call per function-local static |
| Dynamic init of statics | decided in workflow step 6 | needs `.init_array` executed by startup before `main` |
| Virtual functions | allowed | vtables and typeinfo still cost flash even with RTTI off; keep hierarchies shallow |

## Linker-script integration points
| Section | Contents | C++ setup concern |
|---|---|---|
| `.data` | initialized globals | startup copies from flash LMA; keep small, prefer `constexpr` |
| `.bss` | zeroed globals | startup zeroes it; every global static costs RAM here |
| `.init_array` | constructor bodies for statics | must be executed by `Reset_Handler` before `main`, or discarded |
| `.ccmram` | explicit fast-RAM placement | init it in startup like `.data`; many DMA controllers cannot reach it |
| `.ARM.exidx` | unwind tables | present even with exceptions off unless `-fno-unwind-tables` is set |
| heap | `_estack` − `_sheap` | size it or delete `operator new`; never let it collide with the stack |

```ld
/* Enforce the static-initialization decision (workflow step 6). */
.init_array : {
  __init_array_start = .;
  KEEP (*(SORT(.init_array.*))) KEEP (*(.init_array*))
  __init_array_end = .;
  ASSERT((__init_array_end == __init_array_start),
         "dynamic initialization of statics found but policy forbids it")
} > FLASH
```

## Vendor HAL integration layout
```
firmware/
├── vendor/<hal>/        CMSIS device headers, HAL sources — never edited
├── vendor-overlays/     weak-symbol overrides and patched files, listed in build
├── bsp/                 board support: pin maps, clocks, peripheral instances
├── src/                 application code — includes bsp/, never vendor/ directly
├── linker/<mcu>.ld      committed linker script
└── startup/             vendor startup, with C++ init hooks if policy keeps .init_array
```
Application targets link `bsp` → `hal`; nothing in `src/` includes a vendor header directly — that boundary is what makes a later HAL swap or host mock cheap → cpp-hardware-abstraction.

## Rules
- Never edit vendor HAL or CMSIS sources; patch through overlays and weak overrides so vendor updates stay mechanical.
- Never enable exceptions, RTTI, or the heap without a written decision and a measured flash/RAM cost in the repository.
- Never leave `.init_array` neither executed nor discarded; the linker assertion above is the enforcement, not a convention.
- Never place DMA-accessible or ISR-shared buffers in CCM or tightly-coupled RAM without checking the DMA controller's reachable address ranges → cpp-interrupts-and-dma.
- Prefer `-fno-exceptions -fno-rtti -fno-threadsafe-statics` as the starting point for bare-metal targets.
- Never let the toolchain version float; record compiler version in the README and pin it in the build.
- Prefer deleting `operator new`/`operator delete` over shipping an unmeasured default heap.

## Done when
- A fresh clone built with only the documented commands and pinned toolchain produces ELF and BIN artifacts with zero warnings.
- The map file shows `.data`, `.bss`, and every custom region (e.g. `.ccmram`) at the planned addresses, and flash usage is under the part's limit.
- The feature-policy flags in the build file match the policy table, and the linker assertion for `.init_array` passes or the startup demonstrably runs constructors.
- `git diff` against the vendor tree is empty; all vendor modifications live in the overlay directory.
- Startup reaches `main` on target or simulator, and the stack high-water mark is measured with at least 25% margin remaining.
