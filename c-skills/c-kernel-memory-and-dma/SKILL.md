---
name: c-kernel-memory-and-dma
description: Use when allocating or mapping memory in kernel code. Covers kmalloc and kmem_cache, GFP flags and context rules, devm_ managed resources, vmalloc and ioremap, DMA coherent and streaming mappings, scatterlists, IOMMU assumptions, allocation failure handling. Not for userspace allocation (see c-pointers-and-memory), static allocation on MCUs (see c-memory-constrained-programming), mmap to userspace (see c-kernel-char-devices).
---

# Kernel Memory and DMA

## Scope
In: slab allocators, GFP flag selection, devm_ managed resources, vmalloc, ioremap,
coherent/streaming DMA APIs, scatterlists, IOMMU effects, allocation-failure policy.
Out (see other skills): userspace heap discipline → c-pointers-and-memory, MCU static
buffers → c-memory-constrained-programming, mmap file op → c-kernel-char-devices,
device binding of resources → c-kernel-platform-drivers, UAF debugging →
c-kernel-debugging-tracing.

## Workflow
1. **Pick the allocator by lifetime and shape**: `devm_*` for anything tied to a device's
   life (default choice); `kmalloc` for small kernel-only buffers; `kmem_cache` when a hot
   path allocates one struct repeatedly; `vmalloc` only for large, rarely-touched,
   virtually-contiguous needs; DMA buffers via the DMA API only → never `kmalloc` and hand
   the address to a device directly.
2. **Choose GFP from the calling context, not optimism**: `GFP_KERNEL` in process context
   that may sleep; `GFP_ATOMIC` (or better, preallocate) in IRQ/atomic context;
   `GFP_DMA32` only for legacy 32-bit-mask devices without an IOMMU.
3. **Use the DMA API for every device transfer**: `dma_alloc_coherent` for ring/descriptor
   memory; `dma_map_single`/`dma_map_sg` with the right direction for streaming buffers;
   unmap before the buffer is reused by the CPU.
4. **Handle allocation failure honestly**: small allocations get `-ENOMEM` propagation;
   never a NULL deref "because OOM is rare" → c-error-handling for the kernel idiom.
5. **Verify**: KASAN + `debug_objects` + `dma_debug` in dev kernels catch misuse;
   `/proc/slabinfo` and `dma_debug` leak reports after remove confirm nothing leaked →
   c-kernel-debugging-tracing.

## Allocator map
| API | Context | Notes |
|---|---|---|
| `devm_kzalloc(dev, sz, GFP_KERNEL)` | probe-ish process ctx | freed on driver detach — the default for driver state |
| `kmalloc/kfree` | per GFP | ≤ a few pages, physically contiguous |
| `kmem_cache_create` + `kmem_cache_alloc` | per GFP | typed pools; `SLAB_*` flags rarely needed |
| `vmalloc/vfree` | `GFP_KERNEL` only | virtually contiguous; page-table cost per access; never in IRQ |
| `dma_alloc_coherent` | per GFP | CPU and device see same buffer, no mapping calls; cache-coherency guaranteed |
| `dma_alloc_noncontiguous` | per GFP | scatter-backed contiguous view for modern kernels |

- `ioremap`/`devm_platform_ioremap_resource` map device registers, not RAM; add
  `__iomem` and use `readl`/`writel` — pointer arithmetic on MMIO is a review reject →
  c-kernel-platform-drivers.
- `devm_` releases in reverse order at detach; mixing devm and manual free of the same
  object is a double-free generator — pick one per object.

## GFP rules of thumb
- May the call sleep? If yes → `GFP_KERNEL`. If no → preallocate earlier, or `GFP_ATOMIC`
  with a small budget; `__GFP_NOWARN` + fallback path for retryable bulk requests.
- `__GFP_ZERO` instead of a separate `memset`; `GFP_DMA32`/`GFP_DMA` only with a proven
  device mask constraint (check `coherent_dma_mask` in DT) → c-kernel-platform-drivers.
- Never `GFP_NOIO`/`GFP_NOFS` unless you are on a filesystem/block code path and know why.

## Streaming DMA and scatterlists
```c
dma_addr_t dma;
void *buf = dma_alloc_coherent(dev, SZ_4K, &dma, GFP_KERNEL);      /* rings */

struct scatterlist sg;
sg_init_one(&sg, buf, len);
dma_map_sg(dev, &sg, 1, DMA_TO_DEVICE);       /* check return == mapped count */
writel(sg_dma_address(&sg), regs + BUF_ADDR);
/* ... device completes ... */
dma_unmap_sg(dev, &sg, 1, DMA_TO_DEVICE);     /* before CPU touches buf again */
```
- Ownership rule: between map and unmap the **device owns** the buffer; CPU reads there
  are garbage no matter how "cache-coherent" the SoC looks today.
- Always check `dma_mapping_error()` after single mappings; check `dma_map_sg` return
  against the requested count.
- With an IOMMU (`of_iommu`/`dma-iommu` in DT) addresses are IOVAs: masks are soft,
  mappings can fail with `-ENOSPC` under pressure — handle it like any map failure.
- Stacking multiple segments = `dma_map_sg` on a real scatterlist built with
  `sg_alloc_table`; never loop `dma_map_single` and pretend they are contiguous.

## Failure policy
- Propagate `-ENOMEM`; do not retry forever, do not `panic` in a driver.
- Preallocate in probe/open what the IRQ path will need — the IRQ path must not fail for
  memory → c-kernel-interrupts-and-deferred-work.
- On partial init failure, unwind in exact reverse order; devm makes this mostly automatic
  if you allocate before registering anything.

## Rules
- Never hand a raw `kmalloc` pointer to a device; use the DMA API even on coherent arches.
- Never sleep with a `GFP_ATOMIC` allocation in hand or call `GFP_KERNEL` in IRQ context.
- Never mix devm and manual lifetime on the same object.
- Never use `virt_to_bus`/`bus_to_virt` — dead APIs; the DMA API maps addresses.
- Always unmap streaming DMA before the CPU rereads the buffer, in the completion path.
- Always check return values of every allocation and mapping call.

## Done when
- KASAN, `debug_objects`, and `dma_debug` runs (probe → load → remove) report no leaks or
  misuse → c-kernel-debugging-tracing.
- `grep` audit: no raw device addresses derived from `kmalloc`; every MMIO access uses
  `readl`/`writel` on `__iomem`.
- IRQ-path allocations are zero (all preallocated); stress under memory pressure
  (`stress-ng --vm`) degrades with clean `-ENOMEM`, no oops.
- After repeated bind/unbind, `/proc/slabinfo` and dma_debug show flat usage.
- IOMMU-on and IOMMU-off boot variants both pass the device's data-path test.
