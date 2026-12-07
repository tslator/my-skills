---
name: cpp-interrupts-and-dma
description: Use when handling interrupt context, buffer lifetimes, and DMA in C++ firmware. Covers ISR-safe C++ rules, static buffers and placement constraints, cache coherency and maintenance, DMA ownership transitions, lock-free producer-consumer with atomics. Not for RTOS task synchronization (see cpp-rtos-integration), peripheral wrapper design (see cpp-hardware-abstraction), execution-time bounds (see cpp-real-time-execution).
---

# Interrupts and DMA

## Scope
In: ISR-safe C++ rules and forbidden constructs, static ISR buffers and their section placement, cache coherency and maintenance around DMA on cached cores, DMA buffer ownership handoff, and lock-free single-producer single-consumer transfer between interrupt and thread context with `std::atomic`.
Out (see other skills): RTOS queues, task notification, and priority management → cpp-rtos-integration, register wrapper and seam design → cpp-hardware-abstraction, worst-case timing and priority analysis → cpp-real-time-execution, memory region planning → cpp-embedded-project-setup, host-side atomics theory → cpp-concurrency-and-coroutines.

## Workflow
1. **Declare the ISR contract**: every handler is `extern "C"`, never throws, never allocates, never locks. The body does exactly three things: acknowledge the peripheral, move data into a lock-free buffer, exit. Anything longer belongs to thread context → cpp-rtos-integration.
2. **Give every ISR-touched buffer static storage duration**: file-scope `static` or a section-placed object, never the ISR stack for DMA targets, never a local that a transfer outlives. Place DMA buffers in a dedicated section with cache-line alignment (see snippet).
3. **Apply the cache-maintenance table** on cached cores (Cortex-M7 class): clean before TX, clean-invalidate before RX starts, invalidate after RX completes and before reading. Round the address range down to the line start and up to the line end, and never let a DMA buffer share a cache line with CPU-written data — pad or section-isolate it.
4. **Model DMA ownership as a handoff state machine**: exactly one owner at a time (APP → DMA → APP). Only the owner may touch the buffer; the transition is a single store or index update by the releasing side. A buffer with two writers is a corruption bug regardless of timing luck.
5. **Build the SPSC ring with atomics**: one producer (usually the ISR), one consumer (thread context). Producer owns the head index, consumer owns the tail; each reads the other's with acquire, writes its own with release. Size is a power of two so masking replaces modulo.
6. **Set interrupt priorities and critical sections at the platform level**: mask with BASEPRI when an RTOS is present so kernel-aware masking is preserved → cpp-rtos-integration; keep any critical section bounded → cpp-real-time-execution.
7. **Verify**: a max-rate fill test moves every item through the ring with checksums and zero loss; a DMA stress test with caches enabled shows no corrupted first or last cache line; grep proves no forbidden construct appears in any handler body.

## ISR skeleton and forbidden constructs
```cpp
extern "C" void USART1_IRQHandler(void) {
    if (USART1->SR & USART_SR_RXNE) {
        auto byte = static_cast<std::uint8_t>(USART1->DR);  // read clears the flag
        uart_rx_ring.push(byte);   // lock-free SPSC push: no allocation, no lock
    }
    // never: return early without clearing an interrupt source you handled
}
```
| Forbidden in an ISR | Reason |
|---|---|
| `std::mutex`, `lock_guard`, `new`/`delete` | blocking or heap-locked operations in interrupt context |
| exceptions, `try`, throwing calls | unwinder is not ISR-safe; with `-fno-exceptions` this is moot |
| `std::cout`, `printf` | blocking I/O, unbounded runtime → cpp-real-time-execution |
| waiting loops on peripheral flags | unbounded ISR latency; use DMA or a follow-up interrupt |
| `static` locals needing dynamic init | guard variable path is not ISR-safe → cpp-embedded-project-setup |

## Lock-free SPSC ring (ISR producer, thread consumer)
```cpp
template <class T, std::size_t N>            // N must be a power of two
class Spsc {
    static_assert((N & (N - 1)) == 0);
    alignas(32) std::atomic<std::size_t> head_{};   // written by producer only
    alignas(32) std::atomic<std::size_t> tail_{};   // written by consumer only
    std::array<T, N> buf_{};
public:
    bool push(const T& v) {                        // producer (ISR) only
        const auto h = head_.load(std::memory_order_relaxed);
        if (h - tail_.load(std::memory_order_acquire) == N) return false;
        buf_[h & (N - 1)] = v;
        head_.store(h + 1, std::memory_order_release);
        return true;
    }
    bool pop(T& v) {                               // consumer (thread) only
        const auto t = tail_.load(std::memory_order_relaxed);
        if (t == head_.load(std::memory_order_acquire)) return false;
        v = buf_[t & (N - 1)];
        tail_.store(t + 1, std::memory_order_release);
        return true;
    }
};
```
Prefer acquire/release pairing exactly as above; `seq_cst` everywhere hides design errors and costs a `DMB` on ARM. Multi-producer needs are an RTOS queue concern → cpp-rtos-integration.

## Cache maintenance and DMA ownership
| Moment | Operation (CMSIS) | Rule |
|---|---|---|
| Before starting a TX transfer | `SCB_CleanDCache_by_Addr(buf, len)` | memory → cache lines must reach RAM first |
| Before starting an RX transfer | `SCB_CleanInvalidateDCache_by_Addr(buf, len)` | stale dirty line could be written over incoming data |
| After RX completes, before reading | `SCB_InvalidateDCache_by_Addr(buf, len)` | drop any prefetched line so reads see DMA data |
| Buffer declaration | `__attribute__((section(".dma_buffer"), aligned(32)))` | 32-byte lines on M7; never share a line with CPU data |

| Ownership state | May touch buffer | Transition |
|---|---|---|
| APP | application code | app cleans cache, programs DMA, stores state=DMA |
| DMA | DMA engine only | completion ISR invalidates, stores state=APP, notifies consumer |
| APP (recycle) | application code | consumer must not reuse the buffer before state=APP |

## Rules
- Never allocate, lock, print, or call a blocking vendor API inside an ISR; handlers acknowledge, buffer, and exit.
- Never use `volatile` as the synchronization mechanism between ISR and thread; atomics with the stated memory orders or the SPSC ring own that concern.
- Never start a DMA transfer on a buffer the engine does not exclusively own at that moment, and never let the application write a buffer while its state is DMA.
- Never share a cache line between a DMA buffer and CPU-written data on a cached core; pad to the line or isolate the section.
- Prefer acquire/release ordering in SPSC code; relaxed only on the owner's private index, never on the published index.
- Never place a DMA buffer in a memory region the peripheral cannot reach (CCM/ITCM class); region choice comes from cpp-embedded-project-setup.
- Prefer one SPSC ring per ISR-to-thread relationship over one shared multi-user buffer.

## Done when
- Grep over every `IRQHandler` body shows no `new`, `mutex`, `lock`, `printf`, or unbounded wait loop.
- Every DMA buffer is cache-line aligned and lives in its dedicated section, verifiable in the map file, with no other object in the same line.
- The SPSC implementation uses only relaxed/acquire/release orders (grep-verifiable), and a max-rate host or target test moves a full ring of checksummed items with zero loss and zero duplication.
- A DMA stress run with caches enabled shows no corrupted first or last cache line across at least 10k transfers.
- Each buffer's ownership state machine is documented at its declaration, and no buffer is written by both the ISR path and the thread path in the same window.
