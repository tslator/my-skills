---
name: c-ebpf-programs
description: Use when writing BPF programs as a C target. Covers the restricted C subset and verifier constraints, libbpf and bpftool workflow, CO-RE and BTF, maps and pinning, attaching tracepoints, kprobes, XDP and LSM, iteration and memory rules, testing and loading safely. Not for using existing perf and bpf tools (see c-performance-tracing), kernel driver code (see c-kernel-module-basics).
---

# eBPF Programs

## Scope
In: the restricted C subset, verifier rules, libbpf/bpftool workflow, CO-RE and BTF, map
design and pinning, attach types (tracepoint, kprobe/uprobe, XDP, LSM), safe load and test.
Out (see other skills): operating existing perf/bpf tools → c-performance-tracing, kernel
drivers and modules → c-kernel-module-basics, kernel tracing internals →
c-kernel-debugging-tracing, userspace side of perf data → c-performance-tracing.

## Workflow
1. **Pick the attach point before writing code**: tracepoint (stable ABI, preferred),
   kprobe/uprobe (ad-hoc, breaks with kernel changes), LSM (enforcement), XDP/tc (network
   path). Each has different context types and return-code contracts.
2. **Scaffold with libbpf-bootstrap** (`make` builds clang → BPF object → skeleton): one
   `.bpf.c` for kernel side, one userspace `.c` using the generated skeleton — do not hand
   roll `bpf()` syscalls.
3. **Write to the verifier, not to gcc**: bounded loops, no unbounded recursion, no global
   mutable variables (state lives in maps), every memory access provably in bounds.
4. **Load with the verifier log on** (`-g` / `libbpf` debug) and read the rejected insn
   line; the log names the register and the missing bound — fix the bound, do not mask it.
5. **Verify**: unit-test the logic in userspace where possible (vmlinux.h + `bpftool
   skeleton build`), run on the oldest kernel you support, and confirm the program detaches
   cleanly (no pinned leftovers, no leaked fds).

## The restricted C subset
- No unbounded loops (bounded since 5.3; older kernels need `#pragma unroll`), no
  recursion, no varargs, no floating point, no global writable data.
- Stack is 512 bytes: large buffers go in a per-CPU or task-storage map, not locals.
- All kernel memory reads go through `bpf_probe_read_kernel`/`bpf_probe_read_user` (or CO-RE
  `bpf_core_read`) — a raw pointer deref outside provably-safe contexts is rejected.
- Divisions by runtime values need a guard (`if (d == 0) return;`); the verifier will not
  assume your invariant.
- `SEC("tp/...")`, `SEC("kprobe/...")`, `SEC("xdp")`, `SEC("lsm/...")` strings define the
  program type and its context struct; mixing them is the classic verifier error.

## libbpf + bpftool workflow
```c
/* prog.bpf.c — kernel side */
#include "vmlinux.h"
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_tracing.h>

struct {                       /* BTF-defined map */
    __uint(type, BPF_MAP_TYPE_HASH); __uint(max_entries, 1024);
    __type(key, __u32); __type(value, __u64);
} counts SEC(".maps");

SEC("tracepoint/syscalls/sys_enter_openat")
int handle_open(void *ctx) {
    __u32 pid = bpf_get_current_pid_tgid() >> 32;
    __u64 one = 1;
    bpf_map_lookup_or_try_init(&counts, &pid, &one);
    return 0;
}
char LICENSE[] SEC("license") = "GPL";   /* required for GPL-only helpers */
```
```c
/* userspace: skeleton hides loading */
struct prog_bpf *sk = prog_bpf__open_and_load();
prog_bpf__attach(sk);          /* or bpf_program__attach_* per type */
```
- `bpftool prog list`, `bpftool map dump pinned /sys/fs/bpf/myprog` are the runtime
  inspection pair; `bpftool prog xdp|dump xlated` shows what the verifier kept.
- Pin maps you need across restarts (`bpftool map pin`); pinning a *program* is how an XDP
  or LSM hook stays alive after the loader exits.

## CO-RE and BTF
- Compile with `-target bpf -g` so BTF is embedded; `vmlinux.h` (from `bpftool btf dump
  file /sys/kernel/btf/vmlinux format c`) gives kernel struct definitions without headers.
- CO-RE (`bpf_core_read`, `__builtin_preserve_access_index`) relocates field offsets at
  load: one binary runs across kernel versions — this is why modern eBPF does not ship
  per-kernel builds.
- Guard renamed/absent fields with `bpf_core_field_exists()` instead of failing the load.

## Maps in brief
| Type | Use | Watch out |
|---|---|---|
| `HASH` / `PERF_EVENT_ARRAY` | counters, event streaming | perf buffer needs a userspace consumer fd |
| `RINGBUF` | low-overhead events to userspace | kernel ≥ 5.8; reserve/submit discipline |
| `PERCPU_HASH` | hot counters without atomics | not readable consistently across CPUs |
| `TASK_STORAGE` | per-task state without pid keys | local vs global storage semantics differ |
| `ARRAY` | static config from userspace | fixed size; value copy per lookup |

## Rules
- Never ship a BPF program without a `SEC("license")` of "GPL" unless every helper used is
  non-GPL.
- Never dereference untrusted pointers directly; use the probe-read helpers or CO-RE.
- Never keep mutable global state; put it in a map sized with a stated bound.
- Never load without testing on the oldest supported kernel — verifier behavior changes
  between releases.
- Never leave pinned maps or attached programs after the loader exits unless persistence
  was the design; clean up in the loader's exit path.
- Never use kprobes on functions you do not own when a tracepoint exists for the same event.

## Done when
- The program loads on the oldest supported kernel with the verifier log clean (no
  backport hacks left commented out).
- Map contents match a userspace ground truth in a scripted test (open N files, dump map,
  compare).
- Detach and unload leave nothing behind: `bpftool prog list` and `/sys/fs/bpf` are clean.
- The CO-RE binary runs unmodified on at least two kernel versions in CI.
- A crash-risk review pass checked every loop bound, division, and probe-read size.
