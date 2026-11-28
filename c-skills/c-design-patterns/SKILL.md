---
name: c-design-patterns
description: Use when choosing a structural approach in C. Covers opaque handles, function-pointer tables and vtables, state machines, callbacks and context pointers, object-like modules with explicit self arguments, when a pattern is overkill. Not for container implementations (see c-data-structures), concurrency structure (see c-concurrency-and-atomics).
---

# Design Patterns

## Scope
In: the structural idioms that stand in for classes — opaque handles, ops tables, callbacks with context pointers, state machines, config structs, arenas, intrusive nodes.
Out (see other skills): containers → c-data-structures, locks and atomics structure → c-concurrency-and-atomics, public interface policy → c-api-design, file and header layout → c-code-organization.

## Workflow
1. **Pick the smallest pattern that solves today's problem** — check "When a pattern is overkill" before adding structure.
2. **Hide the layout** behind an opaque handle whenever a struct's fields must not become ABI.
3. **Add an ops table only when a second implementation exists or is scheduled**, and keep the indirect call on a cold path.
4. **Give every callback a `void *user_data`** and document its thread and lifetime at the registration site.
5. **Replace a state ladder with a table** as soon as it exceeds four branches; keep a bug-flagging `default`.
6. **Grow published structs via `FOO_CONF_DEFAULT` plus a `.size` check** so a new field never breaks callers.
7. **Verify**: adding a private field or appending an op recompiles implementations but not callers.

## Opaque handle (C's pimpl)
```c
/* foo.h — callers never see the layout; one allocation, fully initialised. */
typedef struct foo foo;                       /* incomplete type: pointer only */
foo *foo_new(int fd);
int  foo_open(foo *self, const char *path);
void foo_free(foo *self);
/* foo.c — the layout is private to the implementation. */
struct foo { int fd; char *buf; size_t len; };
foo *foo_new(int fd) { foo *f = calloc(1, sizeof *f); if (f) f->fd = fd; return f; }
```
- Accessors replace field access, so the struct can grow without an ABI break; unlike C++ pimpl there is no second allocation — the handle is the object.

## Ops tables as vtables
```c
struct foo_ops {
    int  (*open)(struct foo *f, const char *path);
    int  (*read)(struct foo *f, void *buf, size_t n);
};
static const struct foo_ops file_ops = { file_open, file_read };
static const struct foo_ops net_ops  = { net_open,  net_read  };
```
- One `static const` table per implementation; each object stores `const struct foo_ops *ops`.
- ABI: append new ops at the end and NULL-check before calling; inserting or reordering silently shifts every later entry.
- Cost: `ops->read(...)` is an indirect call — it defeats inlining and mispredicts. Keep tables on the cold path (open, per-message dispatch); hot loops get a switch the compiler can jump-table.

## Callbacks with a context pointer
```c
typedef void (*foo_event_fn)(struct foo *f, int ev, void *user_data);
int foo_on_event(struct foo *f, foo_event_fn cb, void *user_data);
```
- `void *user_data` is C's universal extension mechanism: it plays the role of `this` or a captured lambda.
- Document at registration which thread invokes the callback and whether the context must outlive the registration (subscriber) or only the call (one-shot); never store a borrowed context past the call, and clear long-lived registrations before the context dies.

## Object-like modules
```c
void foo_bar(struct foo *self);               /* first arg is self; no hidden this */
int  foo_set_name(struct foo *self, const char *name);
```
- A uniform `foo_` prefix plus explicit `self` reads and greps like a method; use `const struct foo *self` for read-only methods.

## State machines
```c
enum { S_IDLE, S_CONNECT, S_READ, S_WRITE, S_DONE, S_NSTATES };
typedef foo_state_t (*handler_fn)(struct foo *);
static const handler_fn dispatch[S_NSTATES] = { idle_step, connect_step, read_step, write_step, done_step };
foo_state_t foo_step(struct foo *f) {
    if (f->state >= S_NSTATES) { log_bug(); return S_DONE; }  /* flags a bug */
    return dispatch[f->state](f);
}
```
- More than four states: use a `state -> handler` array or a table-driven switch, never nested if/else chains.
- Every switch gets an explicit `default` (every array a bounds check) that flags a bug — assert, log, or return an error — never a silent fallthrough.

## Config structs (init-configurator)
```c
struct foo_conf { size_t size; int flags; size_t buf_len; };
#define FOO_CONF_DEFAULT { .size = sizeof(struct foo_conf) }
struct foo_conf conf = FOO_CONF_DEFAULT;      /* caller sets only what it needs */
conf.buf_len = 4096;
foo *f = foo_new(&conf);
```
- A field added later defaults to zero and breaks no caller; the callee checks `conf->size` against its own `sizeof` (or `offsetof` of the field it wants) before reading newer members — that is the version check.
- Use setter functions instead of bare assignment only when a value needs validation.

## Arenas, pools, intrusive nodes
```c
arena_t a; arena_init(&a, 64 * 1024);
node *n = arena_alloc(&a, sizeof *n);         /* parse tree, request, frame */
arena_reset(&a);                              /* the whole group dies at once */
#define container_of(ptr, type, member) \
    ((type *)((char *)(ptr) - offsetof(type, member)))
```
- Use an arena for a bounded-lifetime group of objects; freeing one arena object individually is a bug. Ownership rules → c-pointers-and-memory.
- An intrusive node lives inside the struct; the list walks nodes and recovers the object with `container_of`. Container detail → c-data-structures.

## When a pattern is overkill
- A vtable with one implementation: a direct call is cheaper; test it through a link seam (c-mocking-and-test-doubles).
- A two-state state machine: a flag or a single `if` is enough; a table buys nothing.
- A singleton for anything you can pass as an argument: hidden global state couples every caller and every test.
- An opaque handle for a struct callers must embed or inspect: keep it transparent.

## Rules
- Never expose a layout when callers only need a handle; forward-declare and pass pointers.
- Never insert or reorder ops-table members after release; append only and NULL-check appended ops.
- Never keep a `void *user_data` past its documented lifetime; clear registrations before the context dies.
- Never write a state ladder longer than four branches as nested if/else; use a table with a bug-flagging default.
- Never add a field to a published config struct without a default initialiser and a `.size` check.
- Never declare a module symbol non-`static` unless a public header exports it; cross-file privates go in a module-prefixed `_internal.h`.

## Done when
- Callers compile against the public header alone; adding a private field rebuilds only the implementation.
- Every callback API states the thread and lifetime of `user_data` at the registration call.
- No state machine with more than four states uses if/else; each has a `default` or bounds check that flags a bug.
- Every ops table in the tree has two or more implementations; single-implementation tables were deleted.
