---
name: c-memory-constrained-programming
description: Use when RAM and flash are scarce. Covers static allocation and arenas, stack sizing and high-water marks, const-in-flash and string tables, section placement, link-time size analysis, compiler size flags, avoiding hidden allocations and recursion, overflow detection. Not for general speed optimization (see c-performance-optimization), heap ownership rules in hosted code (see c-pointers-and-memory), kernel allocation APIs (see c-kernel-memory-and-dma).
---

# Memory-Constrained Programming

## Scope
In: static allocation and arenas, stack sizing/high-water marks, const-in-flash, section
placement, size analysis, compiler size flags, hidden allocations, recursion policy,
overflow detection.
Out (see other skills): speed work → c-performance-optimization, hosted heap discipline →
c-pointers-and-memory, kernel allocators → c-kernel-memory-and-dma, linker mechanics →
c-embedded-project-setup, power → c-low-power-design.

## Workflow
1. **Measure before optimizing**: `arm-none-eabi-size -t -x app.elf` per object, then
   `-Wl,-Map=app.map` + a map analyzer (sizecastl / `arm-none-eabi-nm --size-sort`) to
   name the top ten contributors. Optimize what the map shows, not what you suspect.
2. **Default to static allocation**: one `static` buffer per known need beats a heap on
   small parts — deterministic, fragment-free, visible in the map. When a heap is truly
   needed, use a bounded allocator (arena/pool) sized from measured worst case →
   c-embedded-interrupts-and-dma for ISR-safe pools.
3. **Prove the stack size, don't guess**: fill a watermark pattern, run the worst-case
   scenario (all ISRs firing, deepest call chain), read the high-water mark; add ≥ 25 %
   margin. Repeat after every feature merge — stack bugs arrive with the next release.
4. **Push immutable data to flash**: `const` tables, format strings, state-machine tables
   — verify they landed in `.rodata`/`.text` in the map, not `.data` (a missing `const`
   silently copies the table to RAM at startup).
5. **Set compiler flags for size deliberately**: `-Os -ffunction-sections
   -fdata-sections -Wl,--gc-sections`, `-fno-exceptions -fno-rtti` (C++), LTO where build
   times allow; re-measure after each flag change — some "size" flags cost speed you
   cannot afford.
6. **Verify**: CI fails if `.text` or `.data + .bss` grows beyond the budgeted numbers
   (ratchet on the size report) → c-ci-cd, c-embedded-testing.

## Allocation strategy
| Pattern | When | Notes |
|---|---|---|
| `static` globals | fixed singletons | visible in map; zero runtime cost |
| Arena (bump allocator) | phase-scoped workloads | one `reset()` frees everything; no fragmentation |
| Fixed-size pool | N identical objects | O(1) alloc/free, ISR-safe with a free-list + critical section |
| TLSF/heap | genuinely dynamic lifetimes | measure fragmentation; cap total heap in the linker script |
- No recursion by default (stack usage is path-dependent); if unavoidable, bound depth
  with a counter and test the worst path → c-bare-metal-scheduling.
- Hidden allocations to hunt: `printf` (pulls in vfprintf — use a minimal `siprintf` or
  number formatting by hand), `malloc` inside libraries (set their pools or patch),
  `sprintf` float support (`-u _printf_float` is a flash bomb), large `switch` jump
  tables, and per-call `memcpy` of big structs.
- Variable-length arrays and deep `alloca`: banned in this context — stack overflow on the
  worst input, not the tested one.

## Stack discipline
- Watermark test: fill stack region with `0xDEADBEEF` at startup (startup code or a
  constructor), then `memcheck` over UART/JTAG after the worst-case run →
  c-embedded-debugging for the readout path.
- MPU guard page below the stack (Cortex-M MPU) turns overflow into a fault instead of
  silent corruption → c-microcontroller-fundamentals.
- ISR stack: on Cortex-M the handler mode stack is the same MSP by default — budget for
  nested exceptions; PSP isolation is a separate design decision.
- Deep call chains in parsers: convert recursive-descent parsers to explicit state
  machines with a fixed-depth stack array → c-bare-metal-scheduling.

## Flash-side savings
- String tables: one shared table of `const char *` + indices instead of inline literals
  repeated by the compiler; strip debug strings from release (`NDEBUG` on asserts).
- Section placement: hot ISRs to fast RAM via `__attribute__((section(".ramfunc")))`
  only when measured → c-performance-optimization; cold error paths can stay in flash.
- `-fno-builtin`, `-fno-common`, `-fshort-enums` (ABI caveat), and `-flto` shave
  percent-level amounts — apply as a set and re-measure the whole image.
- Check `.ARM.exidx`/exception tables (C++ EH or `-funwind-tables`) — a forgotten
  `-fno-unwind-tables` can be 10 % of a small image.

## Rules
- Never allocate on the heap what can be static; never heap without a bounded pool.
- Never use recursion or VLAs without a proven depth bound and a test that hits it.
- Never trust a stack estimate: only a measured high-water mark with margin.
- Never enable printf float/varargs "temporarily" without checking the size delta.
- Always keep the size report in CI with a ratchet (growth beyond budget fails the build).
- Always re-measure stack high-water after merging a feature that adds ISRs or depth.

## Done when
- Map analysis names the top consumers and each is budgeted or ticketed.
- Stack high-water ≤ 75 % of allocated stack after the worst-case scenario (documented
  run) with the guard pattern intact.
- Zero VLA/recursion findings in the grep audit; all `const` tables verified in `.rodata`.
- CI size gate passes and the delta vs last release is reported.
- Heap (if any) shows no fragmentation growth over a 24 h soak (free-block histogram
  logged) → c-embedded-testing.
