---
name: cpp-new-embedded-project
description: Use when the user asks to create a new C++ embedded or firmware project. Orchestrates target setup, hardware abstraction, RTOS or bare-metal constraints, resource limits, verification, and firmware delivery through shared target decisions. Not for hosted desktop projects (see cpp-new-project), embedded Linux systems (see cpp-new-linux-project).
Depends-on: cpp-embedded-project-setup; cpp-hardware-abstraction; cpp-embedded-verification; cpp-ci-cd
---

<!-- skill-type: orchestrator -->

# New C++ Embedded Project (Orchestrator)

## Scope
In: collecting target inputs once, applying sub-skills in dependency order, verifying
the result against the memory and timing budgets, reporting decisions and owners.
Out (see sub-skills): all content detail — startup code, linker scripts, register
wrappers, RTOS task design, size levers, HIL rigs, pipeline config — is owned by the
skills listed below, not by this skill.

## Workflow
1. **Collect inputs once** (sub-skills must not re-ask these):
   - MCU part and vendor (drives startup, linker, HAL availability)
   - toolchain (e.g. GNU Arm Embedded / vendor compiler) and its C++ standard ceiling
   - C++ standard and runtime feature policy — exceptions/RTTI on or off; default
     **off** for small MCUs (see the feature-policy table)
   - RTOS choice: bare-metal / FreeRTOS / Zephyr
   - memory budget: flash and RAM ceilings from the part or the product
   - verification hardware available: JTAG probe, eval board, QEMU/simulator, HIL rig
   - whether field updates are required
   Infer what the part number implies; ask for the rest in a single round.
2. **Apply base sub-skills in order** (tools and content owned by each sub-skill):
   1. cpp-embedded-project-setup — startup integration, linker script, memory regions,
      vendor BSP/HAL integration
   2. cpp-toolchain-management — pin the compiler/SDK so host and target builds agree
   3. cpp-resource-constrained-programming — apply the feature policy from step 1,
      static allocation, stack analysis, size levers
   4. cpp-hardware-abstraction — zero-cost register/HAL wrappers, mockable seams that
      make later host tests possible
   5. cpp-interrupts-and-dma **or** cpp-rtos-integration — chosen by the RTOS decision:
      bare-metal selects cpp-interrupts-and-dma; FreeRTOS/Zephyr selects
      cpp-rtos-integration (which still needs cpp-interrupts-and-dma rules where ISRs
      meet DMA)
   6. cpp-real-time-execution — only when step 1 named hard timing bounds
   7. cpp-embedded-verification — host/target test split, QEMU or simulator, HIL, using
      the hardware named in step 1
   8. cpp-ci-cd — cross-compiled target builds plus a host-test job; size gates against
      the memory budget
   Ordering rationale: the linker/memory plan and feature policy precede hardware
   wrappers so wrappers are written under the right constraints; verification precedes
   CI so the pipeline only gates on things that already run locally or on the named rig.
3. **Apply overlays** (base remains required):
   - RTOS decision selects cpp-rtos-integration as a required overlay for
    FreeRTOS/Zephyr projects.
   - Hard deadlines select cpp-real-time-execution as a required overlay.
   - Field updates select cpp-firmware-lifecycle-and-power for init/shutdown ordering,
     low-power transitions, and update/recovery hooks.
4. **Verify**: firmware builds for the target with the pinned toolchain; host tests
   pass; binary size is within the memory budget (report actual vs budget); the
   blinky-equivalent or test harness runs on the available hardware or simulator.
   If a named verification resource is missing, record the gate as blocked with the
   resource needed — never mark it passing.
5. **Report**: the shared decisions (part, toolchain, feature policy, RTOS, budgets),
   which sub-skill owns each generated artifact, and any blocked verification gates.

## Shared target decisions
| Input | Consuming sub-skills |
|---|---|
| MCU part/vendor | cpp-embedded-project-setup, cpp-hardware-abstraction, cpp-embedded-verification |
| Toolchain pin | cpp-toolchain-management, cpp-ci-cd, cpp-resource-constrained-programming |
| Feature policy | cpp-resource-constrained-programming, cpp-rtos-integration, cpp-error-handling |
| RTOS choice | cpp-rtos-integration vs cpp-interrupts-and-dma, cpp-real-time-execution |
| Memory budget | cpp-resource-constrained-programming, cpp-ci-cd size gates, cpp-embedded-project-setup |
| Verification hardware | cpp-embedded-verification, cpp-ci-cd |

## Feature-policy decision
| MCU class | exceptions | RTTI | operator new | rationale |
|---|---|---|---|---|
| Small MCU (< ~64 KB RAM) | off | off | forbidden — static/pool only | unwinding tables and typeinfo cost RAM/flash; allocation failure is unrecoverable |
| Mid (64 KB–1 MB) | off by default | off | pool allocators only | allow exceptions only with a measured size/stack review |
| Large / MPU-equipped | project decision | project decision | pmr pools | may host std::thread-class workloads; still bound allocation to pools |

Record the chosen row in the report; cpp-resource-constrained-programming owns the
compiler flags and the consequences (error handling migrates to cpp-error-handling).

## Rules
- Never duplicate sub-skill content (linker scripts, register wrappers, RTOS task
  code, CI YAML) in this skill or the generated project beyond what sub-skills prescribe.
- Never leave the exceptions/RTTI/new policy implicit — it is a recorded decision with
  a rationale, not a compiler-flag accident.
- Host-testable logic must not depend on target headers without a seam provided by
  cpp-hardware-abstraction.
- Inputs collected in step 1 are never re-asked by sub-skills.
- If a required sub-skill is unavailable, stop at that ownership boundary and report
  the blocked handoff instead of inventing its content.

## Done when
- The target firmware builds with the pinned toolchain and links within the memory
  budget (size report attached).
- Host tests pass, and every host-tested module reaches its logic through a
  cpp-hardware-abstraction seam, not target headers.
- The blinky-equivalent or harness ran on the hardware or simulator named in step 1,
  or the missing resource is reported as a blocked gate.
- The report names every shared decision, its consuming sub-skills, applied overlays,
  and blocked gates.
