---
name: cpp-resource-constrained-programming
description: Use when constraining C++ runtime features and footprint for target limits. Covers exceptions and RTTI disable policy and its consequences, static allocation strategies, stack usage analysis, binary size reduction, container and string alternatives, linker diagnostics. Not for hosted allocation tuning (see cpp-memory-and-allocation), real-time bounds analysis (see cpp-real-time-execution), linker script layout (see cpp-embedded-project-setup).
---

# Resource-Constrained C++

## Scope
In: the project-wide decision to disable exceptions and RTTI and every consequence that follows, static allocation patterns (fixed-capacity containers, pools, `pmr` over static buffers), per-task stack sizing from call-graph analysis, binary size levers applied in order, and linker/map diagnostics that prove each lever landed.
Out (see other skills): hosted allocator tuning and `pmr` strategy off-target → cpp-memory-and-allocation; timing consequences of allocation and unwinding → cpp-real-time-execution; memory regions, sections, linker scripts → cpp-embedded-project-setup; error-model design once exceptions are gone → cpp-error-handling; container and algorithm selection on hosted builds → cpp-containers-and-algorithms; measured throughput work → cpp-benchmarking; general warning/optimization flag policy → cpp-compiler-linker-usage.

## Workflow
1. **Write down the budget first**: flash and RAM totals from the datasheet, minus the reserved regions, split into code, data, heap, and per-task stacks. Every later step is judged against these numbers, not taste.
2. **Decide exceptions and RTTI as one project-wide switch**: disable when flash headroom is under ~10%, when any path has a timing bound (unwinding cost is path-dependent → cpp-real-time-execution), or when the safety case forbids it. Keep them only with a written justification; the flag applies to every translation unit and every library you link.
3. **Sweep for consequences**: with `-fno-exceptions`, a failed `operator new` calls `std::terminate`, so every allocating facility becomes a latent abort — grep for `try`, `catch`, `throw`, `dynamic_cast`, `typeid`, and for allocating containers (`std::string`, `std::vector`, `std::map`, `std::function` with captures) on firmware paths.
4. **Replace allocating facilities** with the static patterns below; choose per use site: fixed-capacity type, plain array plus count, or `pmr` over a static buffer when capacity is genuinely variable but bounded.
5. **Size stacks from worst case, not averages**: compile with `-fstack-usage`, run the `.su` files through a call-graph tool from every entry point (each task, each ISR), take the max chain, add margin, then confirm on target with a fill-pattern watermark.
6. **Pull size levers in the table's order**, measuring `size -A` before and after each one; stop when the budget is met — later levers cost debuggability.
7. **Verify**: committed size baseline, map-file diff showing the expected sections gone, stack report for every entry point, and a CI gate that fails on size or stack regression.

## Feature-disable consequences
| Flag | What breaks or changes | Required response |
|---|---|---|
| `-fno-exceptions` | `try`/`catch`/`throw` are compile errors; failed `new` and `vector::at` call `std::terminate`; `<new>` `noexcept` overloads become the only checked form | error codes or `expected` → cpp-error-handling; ban allocating containers on firmware paths |
| `-fno-rtti` | `dynamic_cast` and `typeid` are compile errors; some libraries refuse to build (check each third-party dependency) | tag enums, CRTP, or function-pointer dispatch → cpp-object-oriented-design |
| both | exception-unwinding tables (`.ARM.exidx`/`.ARM.extab`, `.eh_frame`) shrink or vanish — this is the saving, verify it in the map | keep `-funwind-tables` off unless a profiler or crash handler needs it |
| `-fno-exceptions` + STL | libstdc++/libc++ still instantiate throwing code in headers; warnings are expected, not errors | do not "fix" warnings by re-enabling exceptions project-wide |

## Static allocation patterns
```cpp
// Fixed-capacity sequence: no allocator, capacity is a type parameter.
template <typename T, std::size_t N> class FixedVector {
    T data_[N];
    std::size_t size_{};
public:
    bool push_back(const T& v) { if (size_ == N) return false; data_[size_++] = v; return true; }
    // full interface omitted; overflow is a checked bool, never an abort
};
// Bounded variable capacity: pmr over a buffer you own. Overflow fails the
// allocation instead of growing — only valid when callers handle nullptr.
std::byte buf[2048];
std::pmr::monotonic_buffer_resource pool{buf, sizeof(buf)};
```
- Prefer `std::array` + index for fixed sets, `std::string_view` for read-only text, and a `FixedVector`/`FixedString` for growth; a pool of same-size message structs beats any container for message traffic.
- `pmr` needs exceptions-free overflow behavior: pair `new (std::nothrow)` with a null-check, or wrap allocation in a checked API → cpp-memory-and-allocation owns hosted tuning.

## Size levers, in order
| Lever | Typical saving | Cost / risk |
|---|---|---|
| `-ffunction-sections -fdata-sections` + `-Wl,--gc-sections` | 5–20% | none; verify constructors in dropped sections are not needed |
| `-fno-exceptions -fno-rtti` | 5–15% on C++-heavy code | consequences table above |
| drop `iostream`/`locale`, use `snprintf` or a small printf | 10–40 kB | formatting discipline in reviews |
| newlib-nano / `--specs=nano.specs` | 10–30 kB | float printf needs `-u _printf_float`, which erases the win — opt in per binary |
| `-Os` instead of `-O2` | 5–15% | speed; revisit only paths a measurement says are hot → cpp-benchmarking |
| `-flto` (or `-flto=auto`) | 5–15% | build time, weirder map files → cpp-compiler-linker-usage |
Diagnostics that prove a lever landed: `-Wl,--print-memory-usage` on every link, `size -A` diff per lever, `bloaty` (or a map-file diff) per PR, and a check that `.ARM.exidx`/`.eh_frame` actually shrank after disabling exceptions.

## Rules
- Never mix translation units compiled with and without exceptions or RTTI; the policy is one project-wide switch recorded in the build file.
- Never use `std::string`, `std::vector`, `std::map`, or capturing `std::function` on a firmware path when exceptions are off — allocation failure is `std::terminate`, not a catchable error.
- Never size a task stack from average or observed usage; use call-graph worst case plus margin, confirmed by on-target watermark.
- Never take a size lever without a before/after `size -A` measurement committed next to the budget.
- Never enable float printf formatting project-wide; opt in per binary with the reason written down.
- Prefer `-Os` plus the cheap levers over `-O2` plus aggressive inlining until a measurement justifies the swap.
- Never re-enable exceptions to silence an STL warning; fix the use site instead.

## Done when
- The build file records `-fno-exceptions -fno-rtti` (or their justified absence), and a grep shows no `try`, `catch`, `throw`, `dynamic_cast`, or `typeid` anywhere in the tree.
- A stack report exists for every entry point; each task stack is at least worst-case chain plus 25% margin, and the on-target fill-pattern watermark stays below 75% of every stack.
- A committed `size -A` baseline and map diff show each claimed lever's section actually shrank, and `--print-memory-usage` fits the budget with the reserved regions subtracted.
- No allocating standard container appears on a firmware path, or each exception is on a written allowlist with justification.
- A CI step fails the build when the binary exceeds the committed size baseline by more than the agreed tolerance.
