---
name: c-pointers-and-memory
description: Use when allocating memory or reasoning about pointer ownership and lifetimes. Covers malloc calloc realloc free, ownership transfer conventions, pointer arithmetic, arena and pool patterns, leaks, dangling pointers, double free, reallocation failure handling. Not for buffer sizing (see c-strings-and-buffers), static allocation on small targets (see c-memory-constrained-programming), kernel allocators (see c-kernel-memory-and-dma).
---

# C Pointers and Memory

## Scope
In: heap allocation with malloc/calloc/realloc/free, pointer ownership and lifetime conventions, safe reallocation, array sizing, arena and pool strategies, leaks, dangling pointers, double free, use-after-free, cleanup unwinding.
Out (see other skills): buffer bounds and string sizing → c-strings-and-buffers; static allocation on MCUs → c-memory-constrained-programming; kernel allocators and DMA → c-kernel-memory-and-dma; error-code and unwinding policy → c-error-handling; sanitizer tooling and flags → c-sanitizers-and-runtime-checks; container internals → c-data-structures.

## Workflow
1. **Classify every pointer before writing code.** Label each parameter and return value as borrowed, owning, or transfer (table below) and state the label in the header comment. A pointer that cannot be classified means the API is wrong — fix the design (see c-api-design).
2. **Allocate arrays with `sizeof(*p)` and an overflow-checked count** (idioms below). Use calloc when the memory must start zeroed, malloc otherwise.
3. **Grow with the safe realloc idiom**: assign the result to a temporary pointer, check it, only then overwrite the original.
4. **Free and null** in the owner at the release point; borrowers never free.
5. **Unwind partial construction with a goto ladder** in any function that acquires more than one allocation (pattern below; full policy in c-error-handling).
6. **Pick the allocation strategy for hot paths**: when many same-sized objects are allocated and freed together, replace per-object malloc with an arena or pool (decision table below).
7. **Verify**: run the test suite under AddressSanitizer plus LeakSanitizer, and under valgrind memcheck on toolchains without ASan; all must report zero leaks, zero invalid frees, zero use-after-free (see c-sanitizers-and-runtime-checks).

## Ownership vocabulary
Header comments on functions that touch heap pointers use exactly these labels:

| Label | Meaning | Who frees |
|---|---|---|
| borrowed | valid only for the duration of the call | the caller (the owner) |
| owning | the callee keeps the pointer past the call | the callee, at a documented point |
| transfer | caller hands ownership to the callee | the callee |
| transfer (return) | callee hands ownership to the caller | the caller |

```c
/* buf:    borrowed — must outlive the call; caller keeps ownership.
 * return: transfer — newly allocated copy, caller frees with free(). */
char *name_dup(const char *buf);
```

- One owner per allocation, named at the declaration. If two modules need the data, one owns and the other borrows, or the API duplicates it.
- Duplicating APIs own their result: strdup-style functions return a transfer pointer, and the header names the matching destructor (`free`, `my_cfg_destroy`, ...).

## Allocation idioms
```c
/* Array allocation: sizeof(*p) survives type changes; count is checked. */
if (n > 0 && n > SIZE_MAX / sizeof(*p))
    return -ENOMEM;
T *p = malloc(n * sizeof(*p));

/* Safe realloc: the original pointer survives failure. */
T *tmp = realloc(p, n * sizeof(*p));
if (!tmp)
    return -ENOMEM;      /* p is still valid and still owned */
p = tmp;

/* Free and null: a later use crashes or is caught, never silently works. */
free(p);
p = NULL;
```

- Never `p = realloc(p, ...)` — on failure the original block is lost and leaks.
- `realloc(p, 0)` is implementation-defined; free explicitly instead.
- Double free and use-after-free are prevented by discipline, not detection: free only in the owner, null immediately, and never keep a borrow alive past the owner's free.

## Cleanup with a goto ladder
```c
int build(Thing **out) {
    int rc;
    Thing *t = calloc(1, sizeof(*t));
    if (!t) return -ENOMEM;
    t->name = strdup(name);
    if (!t->name) { free(t); return -ENOMEM; }
    rc = open_fd(t);
    if (rc) goto err_name;
    *out = t;
    return 0;
err_name:
    free(t->name);
    free(t);
    return rc;
}
```
Two resources may be freed inline; three or more use the ladder with labels in reverse acquisition order. Error-code choice and propagation rules live in c-error-handling.

## Arena or malloc
| Situation | Strategy |
|---|---|
| Long-lived objects with independent lifetimes | per-object malloc/free |
| Many allocations freed together at one point | arena: allocate freely, release once |
| Fixed-size records, fragmentation or latency sensitive | free-list pool over a static buffer |
| Kernel or deeply embedded targets | out of scope → c-kernel-memory-and-dma, c-memory-constrained-programming |

An arena beats malloc when allocation counts are high, lifetimes are batched, and peak footprint is bounded and proven. It loses when objects die individually — then it is a leak with extra steps.

## Iterator and borrow invalidation
- Growing an array with realloc invalidates every borrow into the old buffer; after growth, re-derive borrows from indices and never keep stale pointers (applies to containers in c-data-structures too).
- Storing a borrow in a struct beyond the call requires an owning field or a documented lifetime contract in the header comment.
- A function that frees through a caller's pointer takes a pointer-to-pointer and nulls it, or documents that all borrows die at the call.

## Rules
- Never assign a realloc result directly onto its source pointer; always use a temporary and check it first.
- Never size an array with `sizeof(Type)` when `sizeof(*p)` is available; never multiply a count without the SIZE_MAX overflow check.
- Every heap pointer has exactly one documented owner; borrowers never call free.
- Free and null in the owner; never store, return, or compare a pointer after freeing it.
- Every allocation site has a documented matching free point; no allocation without one.
- Header comments state borrowed, owning, or transfer for every pointer parameter and return value.

## Done when
- Every pointer in changed headers carries a borrowed, owning, or transfer annotation that matches the implementation.
- All realloc sites use a temporary pointer; all array allocations check count overflow before multiplying.
- ASan+LSan (or valgrind memcheck where ASan is unavailable) runs clean on the test suite: zero leaks, zero invalid frees, zero use-after-free.
- Every multi-acquisition function releases all earlier resources on every failure path, proven by a fault-injection test per allocation site (see c-unit-testing).
