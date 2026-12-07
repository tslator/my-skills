---
name: cpp-memory-and-allocation
description: Use when controlling allocation behavior, alignment, and memory resources in C++ programs. Covers operator new and delete customization, pmr memory resources and pools, alignment and over-allocation, allocation failure strategy, fragmentation diagnosis. Not for ownership design (see cpp-raii-and-ownership), leak and UB detection (see cpp-sanitizers-and-dynamic-analysis), embedded footprint budgets (see cpp-resource-constrained-programming).
---

# C++ Memory and Allocation

## Scope
In: choosing and configuring allocation mechanisms — pmr memory resources and pools, per-container allocators, global `operator new`/`operator delete` replacement, alignment and over-aligned types, allocation failure policy, diagnosing fragmentation and allocator overhead.
Out (see other skills): who owns what → cpp-raii-and-ownership; leak, use-after-free, and mismatched-free detection → cpp-sanitizers-and-dynamic-analysis; hard footprint budgets on targets → cpp-resource-constrained-programming; placement new and construction protocols → cpp-value-semantics-and-initialization; heap-profiling tool workflow → cpp-debugging-and-profiling.

## Workflow
1. **Confirm allocation is the problem**: profile before customizing. If allocator time is under a few percent of runtime, keep default `new` and stop here.
2. **Escalate through the strategy ladder** in order: reserve container capacity → pass a pmr allocator at the call site → implement a custom `memory_resource` → replace global `operator new`. Take the next rung only when the current one cannot reach the hot allocations; third-party code is the usual reason it cannot.
3. **Pick the pmr resource** from the table below: `monotonic_buffer_resource` for scratch, `unsynchronized_pool_resource` for many same-size objects on one thread, `synchronized_pool_resource` when the pool is shared across threads.
4. **Wire resources through constructors**: pmr types take a `memory_resource*` as the last constructor argument; propagate the enclosing resource into every member that allocates. Resources are borrowed — pass pointers, never transfer ownership.
5. **Handle alignment explicitly**: over-aligned types (`alignof(T) > alignof(std::max_align_t)`) need C++17 aligned `operator new(size, align_val_t)`; on C++14 toolchains they misalign silently unless allocated via `posix_memalign` or `_aligned_malloc`.
6. **Fix the failure policy**: throwing `new` is the default; `nothrow` only where the caller has a real degradation path. Decide once per project whether `std::bad_alloc` is caught at a top level or the process restarts, and record it.
7. **Diagnose fragmentation before switching allocators**: compare RSS against live heap (heap profile versus `ps`); if the gap grows with uptime, pool or arena the churning size class, then re-measure.
8. **Verify**: a benchmark shows the intended allocation count or latency improved, sanitizers pass on pool paths, and no allocation outlives the resource that served it.

## Strategy ladder
| Situation | Mechanism | Why |
|---|---|---|
| Known-size container growth | `reserve()` or sized construction | removes reallocation churn with no custom code |
| Per-request or per-phase scratch | `pmr::monotonic_buffer_resource` | bump allocation, free-all at scope exit, no per-object cost |
| Many same-size objects, one thread | `pmr::unsynchronized_pool_resource` | size-class recycling without lock overhead |
| Same, shared across threads | `pmr::synchronized_pool_resource` | one pool lock beats per-object locking |
| Third-party code you cannot thread an allocator through | replace global `operator new`/`delete` | last resort: changes every allocation in the process |

## pmr resources and lifetimes
```cpp
// C++17: scratch arena for one request; everything frees at scope exit.
std::byte scratch[64 * 1024];
std::pmr::monotonic_buffer_resource arena{scratch, sizeof scratch};
std::pmr::vector<Job> jobs{&arena};   // overflow falls back to new_delete_resource
```
| Resource | Memory comes from | Freed | Use when |
|---|---|---|---|
| `null_memory_resource` | nothing — throws `bad_alloc` | never | proving a path allocates nothing |
| `monotonic_buffer_resource` | caller buffer, then upstream | all at destruction | parsing, request-scoped work |
| `unsynchronized_pool_resource` | upstream, per size class | per object | single-thread hot loops |
| `synchronized_pool_resource` | upstream, per size class | per object | pools shared across threads |
| `new_delete_resource` | global `operator new` | per object | upstream for the pools above |

## Alignment and failure
```cpp
struct alignas(64) Ring { /* ... */ };
Ring* r = new Ring;   // C++17: calls operator new(size, align_val_t{64})
void* p = ::operator new(sizeof(Ring), std::align_val_t{64}); // explicit form
```
- C++17 and later: aligned `operator new`/`delete` are automatic for over-aligned types on GCC, Clang, and MSVC; a custom global replacement must provide the `align_val_t` overloads or over-aligned types fall back to the unaligned pair.
- C++14 and earlier: `new Ring` may under-align; allocate manually and placement-construct, or raise the toolchain floor.
- Failure strategy: catch `std::bad_alloc` only where you can shed load, drop a cache, or fail one request; everywhere else let it terminate the process rather than continue in a degraded state nobody tests.

## Rules
- Never mix allocators between allocation and deallocation — `malloc`/`delete`, or an object freed by a different pool than allocated it is undefined behavior.
- Never replace global `operator new` without a recorded benchmark and rationale; it silently changes third-party and standard-library behavior.
- Never let a `memory_resource` or its backing buffer die before the containers using it; declare resources before those containers.
- Never allocate over-aligned types with plain `new` or `malloc` on pre-C++17 toolchains.
- Never use `nothrow` new to avoid deciding what failure means; every null check needs a tested degradation path.
- Prefer pmr over hand-rolled allocators: standard resources are tested, switchable per call site, and portable across compilers.
- Prefer `reserve()` at construction over incremental growth whenever the element count is known.

## Done when
- Every custom allocator or global `operator new` replacement carries a before/after benchmark recorded in the repository.
- No raw `malloc`/`free` or `posix_memalign` remains outside pmr adapters or documented third-party shims.
- Every pmr resource is declared before, and provably outlives, every container using it.
- Over-aligned types compile and run correctly on every supported compiler, or the C++17 floor is documented.
- Leak and mismatched-free sanitizer runs pass on the pooled paths (cpp-sanitizers-and-dynamic-analysis).
- The allocation failure policy is written down and matches the code: `nothrow` appears only where checked.

