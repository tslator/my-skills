---
name: c-data-structures
description: Use when implementing or selecting containers. Covers linked and intrusive lists, dynamic arrays, ring buffers, hash tables, trees and heaps, comparison and hashing contracts, allocation strategy per container. Not for allocation ownership rules (see c-pointers-and-memory), cache-oriented layout tuning (see c-performance-optimization), kernel list APIs (see c-kernel-subsystem-frameworks).
---

# C Data Structures

## Scope
In: container selection, dynamic arrays, singly and doubly linked lists, intrusive lists, ring buffers, hash tables, binary heaps, sorted-array lookup, trees and B-trees, comparison and hashing contracts, per-container allocation strategy, iteration invalidation rules.
Out (see other skills): ownership and allocator rules → c-pointers-and-memory; cache-oriented layout tuning → c-performance-optimization; kernel list APIs → c-kernel-subsystem-frameworks; lock-free memory ordering → c-concurrency-and-atomics; opaque handles and vtables → c-design-patterns.

## Workflow
1. **Write the operation profile first**: which operations dominate (append, lookup, iterate, splice), how often, and whether iteration order matters.
2. **Match the profile to the selection table.** The dynamic array is the default answer; deviate only when the table names a better container.
3. **Fix the contracts**: strict total order for comparators, equal-keys-equal-hash for hashing, and the erase-while-iterating rule per container.
4. **Pick the allocation strategy** from the strategy table; ownership and realloc-failure rules live in c-pointers-and-memory.
5. **Verify**: boundary tests (empty, one element, resize boundary, ring full, tombstone reuse) pass under ASan (see c-sanitizers-and-runtime-checks).

## Selection table
| Operation profile | Container | Why |
|---|---|---|
| append at end, iterate often | dynamic array | amortised O(1) push, cache-linear iteration; middle insert is O(n) |
| hold an iterator across insert, O(1) splice | doubly linked list | stable node addresses; singly linked needs the predecessor to splice |
| no per-node allocation (embedded, kernel-adjacent) | intrusive list | node lives inside the struct, zero extra malloc |
| fixed-capacity FIFO, producer/consumer | ring buffer | O(1) push/pop, zero allocation, power-of-two mask |
| lookup by key | hash table | average O(1); chaining or open addressing (below) |
| priority queue, repeated min/max | binary heap | O(log n) push and pop, array-backed |
| build once, look up many | sorted array + bsearch | O(log n) lookup with array cache behaviour; beats a tree |
| ordered iteration or range queries | balanced tree or B-tree | in-order walk, O(log n) seek to a range start |

## Growable array (the default)
```c
typedef struct { int *data; size_t size, cap; } Vec;
int vec_reserve(Vec *v, size_t n) {        /* call when the count is known */
    if (n <= v->cap) return 0;
    size_t cap = v->cap ? v->cap * 2 : 8;
    while (cap < n) cap *= 2;
    int *tmp = realloc(v->data, cap * sizeof(*tmp));
    if (!tmp) return -1;                   /* original buffer survives */
    v->data = tmp; v->cap = cap; return 0;
}
int vec_push(Vec *v, int x) {
    if (v->size == v->cap && vec_reserve(v, v->cap + 1)) return -1;
    v->data[v->size++] = x; return 0;
}
```

## Intrusive list
The node lives inside the struct; the list links nodes, not values, so there is no per-node allocation and splice is O(1).
```c
#include <stddef.h>
typedef struct List { struct List *next, *prev; } List;
static inline void list_init(List *e) { e->next = e->prev = e; }
static inline void list_add(List *e, List *head) {   /* insert after head */
    e->next = head->next; e->prev = head;
    head->next->prev = e; head->next = e;
}
#define container_of(ptr, type, member) \
    ((type *)((char *)(ptr) - offsetof(type, member)))
typedef struct Task { int id; List link; } Task;
Task *t = container_of(head->next, Task, link);  /* node -> containing struct */
```
Erase while iterating: save `next = cur->next` before unlinking `cur`, then advance to the saved pointer.

## Ring buffer
Fixed capacity, O(1) push/pop, one allocation at init. Use a power-of-two capacity so the wrap is a mask, not a modulo:
```c
typedef struct { int *buf; size_t cap, head, tail; } Ring;   /* cap = 2^k */
size_t count = (r->tail - r->head) & (r->cap - 1);  /* unsigned wrap */
size_t slot  = r->tail & (r->cap - 1);              /* index for the next push */
```
Full and empty both give `head == tail`: disambiguate with a separate `count` (full capacity usable) or lose one slot (full when `count == cap - 1`). Single-producer single-consumer works lock-free with `atomic_size_t` head and tail; memory-order choice → c-concurrency-and-atomics.

## Hash table
- Chaining keeps entry addresses stable and suits large values; open addressing is cache-linear with entries inline, but deletes need tombstones.
- Keep load factor ≤ 0.7; double the table and rehash when `count >= cap * 0.7`. Tombstones count toward the load factor; rebuild when they exceed a quarter of the table.
- Hash over key bytes with FNV-1a or xxhash. Never hash the pointer when the key is string content — equal keys must hash equal wherever they live.
- Equality must be reflexive, symmetric, transitive, and consistent with the hash: `equal(a, b)` implies `hash(a) == hash(b)`.

## Binary heap
Array-backed: parent of `i` is `(i-1)/2`, children `2i+1` and `2i+2`. `sift_up` swaps while the node is smaller than its parent; `sift_down` swaps with the smaller child. O(log n) push and pop, O(n) build by sifting down from `n/2 - 1`. For decrease-key, store the array index in the entry so sifts repair the back-reference.

## Comparison contracts
`qsort` and `bsearch` take `int cmp(const void *, const void *)` returning negative, zero, or positive. The comparator must be a strict total order — antisymmetric and transitive — or the result is silently unsorted.
```c
static int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a, y = *(const int *)b;  /* deref the pointed-to int */
    return (x > y) - (x < y);                      /* never x - y: overflows */
}
```
Two classic bugs: comparing `a` and `b` as pointers instead of dereferencing (orders addresses, not values), and returning the subtraction (overflows for large magnitudes, truncates for floats).

## Allocation strategy
| Container | Strategy |
|---|---|
| dynamic array | factor 2 amortises push to O(1) but copies O(n) per resize; 1.5 wastes less memory; `reserve(n)` when the count is known |
| linked list, tree | per-node malloc, or a slab/arena when nodes are same-sized and freed in batches (see c-pointers-and-memory) |
| hash table | one block for buckets; chaining mallocs per entry, open addressing stores entries inline |
| ring buffer | one fixed allocation at init; never grows |

## Rules
- Never use a comparator that is not a strict total order; never return a subtraction of two ints or floats from one.
- Never hash a pointer when the key is the pointed-to content; equal keys must hash equal.
- Never insert or erase during a hash-table iteration; never dereference a list node after unlinking it.
- A vector push may realloc and kills every borrow into the buffer; index instead if the loop pushes.
- Prefer the dynamic array unless the selection table names a better container for the profile.
- Reserve capacity when the element count is known instead of relying on repeated doubling.
- A ring buffer must disambiguate full from empty with a count or a deliberately lost slot; never guess.

## Done when
- The chosen container matches the operation profile in the selection table, and any deviation is justified in a comment.
- Every comparator is a strict total order and every hash/equality pair satisfies the contract above.
- Boundary tests pass: empty, single element, resize boundary, ring full and empty, tombstone reuse.
- Every destroy path is leak-free under ASan or valgrind (see c-pointers-and-memory, c-unit-testing).
