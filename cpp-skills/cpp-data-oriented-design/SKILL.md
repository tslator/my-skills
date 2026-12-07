---
name: cpp-data-oriented-design
description: Use when organizing data layouts and processing around locality and measurable throughput needs. Covers struct-of-arrays versus array-of-structs, cache-aware iteration, handle-based identity, batch processing pipelines, profiling-guided layout changes. Not for micro-optimization without measurement (see cpp-benchmarking), container selection within existing layouts (see cpp-containers-and-algorithms), allocator tuning (see cpp-memory-and-allocation).
---

# C++ Data-Oriented Design

## Scope
In: entity and component layout decisions (AoS, SoA, AoSoA, hot/cold splits), cache-aware iteration order, handle-based identity for dense storage, batched system pipelines, and the measurement gates that justify a layout change.
Out (see other skills): benchmark methodology and regression gates → cpp-benchmarking, choosing standard containers inside a fixed layout → cpp-containers-and-algorithms, pools and memory-resource tuning → cpp-memory-and-allocation, profiler workflows and flamegraphs → cpp-debugging-and-profiling, pattern selection → cpp-design-patterns, alignment mechanics → cpp-memory-and-allocation.

## Workflow
1. **Gate the work on evidence.** Require a profile or benchmark showing the hot loop is memory-bound (cache misses per element, low IPC) before touching a layout → cpp-benchmarking, cpp-debugging-and-profiling. No evidence, no redesign.
2. **Map field usage per loop.** For each hot loop, list which struct fields it actually reads or writes. A loop touching 2 of 12 fields is the SoA candidate; a loop touching all of them is not.
3. **Pick the layout** from the selection table. Default to array-of-structs; split only fields proven hot, and keep cold data in a parallel side table (hot/cold split) rather than duplicating anything.
4. **Replace identity with handles** whenever storage is dense and may move: index plus generation counter, never a pointer or reference into a growable array.
5. **Restructure processing as batched systems**: run each system over the whole entity set before the next system starts (component-major), instead of doing all work for one entity at a time (entity-major).
6. **Make iteration linear**: contiguous arrays, no pointer chasing in the inner loop, indices or spans across function boundaries. Container choices inside a chosen layout → cpp-containers-and-algorithms.
7. **Measure every step** against the gate table. Keep a change only when it passes; revert layout changes that do not move the number — two half-wins that cancel are worse than neither.
8. **Size the storage** with fixed capacity or reserve-before-bulk-insert; allocation strategy for the dense arrays → cpp-memory-and-allocation.
9. **Verify**: rerun the original benchmark and profile; cache misses per entity must drop, not just wall time.

## Layout selection
| Situation | Layout | Why |
|---|---|---|
| Loop touches most fields together | array-of-structs | one cache line per entity, no split bookkeeping |
| Loop touches 1–3 fields of many entities | struct-of-arrays | each array streams; no wasted bytes per line |
| SIMD over a few fields, moderate field count | AoSoA (SoA of N-entity tiles) | one tile fills a vector register |
| Mixed hot/cold fields | hot SoA + cold side table | hot array stays dense; cold data costs a miss only in cold paths |
| Sparse presence (many entities lack the data) | separate component array + handle indirection | absent components cost zero cache lines |

Keep SoA splits to fields a profile proves hot; every split adds a parallel array to keep in sync, and unproven splits are pure maintenance cost.

## Handle-based identity
```cpp
struct Handle {
    uint32_t index;
    uint32_t generation;   // bumped when the slot is recycled
    bool valid(const Storage& s) const { return s.generation(index) == generation; }
};
```
- Storage owns a free list of slots; create bumps the generation, destroy bumps it again and pushes the index back.
- Handles are safe to store across frames and across `vector` growth; pointers and references into the dense arrays are not.
- Stale handles fail `valid()` instead of aliasing a new entity — check at system boundaries, not in inner loops.

## Batched pipeline
```cpp
for (auto& p : positions)  p += velocities * dt;        // system 1 streams two arrays
for (size_t i : dirty)     spatial.update(i, positions[i]); // system 2
for (auto& t : transforms) upload(t);                   // system 3
```
Component-major ordering keeps each loop's working set in L1/L2. Interleaving systems per entity evicts the arrays between touches.

## Measurement gates
| Check | Tool | Keep the change when |
|---|---|---|
| Wall time on a representative workload (≥1k entities) | benchmark → cpp-benchmarking | ≥5% faster, outside run-to-run noise |
| Cache misses per entity | perf counters → cpp-debugging-and-profiling | misses drop, not just time |
| Memory footprint | RSS delta | growth stays within the agreed budget |
| Build time and clarity | build timing | the split is justified by the rows above, not hoped for |

## Rules
- Never change a layout without a before/after measurement on a representative workload; speculative SoA is a regression with extra code.
- Never store raw pointers or references as entity identity in dense storage; prefer index-plus-generation handles.
- Never split more fields than a profile proves hot; keep the rest in one struct.
- Never interleave unrelated systems inside one entity loop when the arrays exceed L2; batch per system.
- Prefer reserve() before bulk insertion so references stay valid and growth does not silently invalidate iteration.
- Prefer reverting a layout change that misses the gate over keeping it "for symmetry".

## Done when
- A recorded before/after benchmark and cache-miss count exist for every layout change, and each kept change passes the gate table.
- No entity identity is stored as a pointer or reference into growable storage; searching the redesigned code for such members returns nothing.
- Stale-handle tests show recycled slots cannot be accessed through old handles.
- Each hot loop iterates contiguous arrays with no pointer chasing, verified by reading the loop or a fresh profile.
- Reverted experiments left no dead layout code behind.
