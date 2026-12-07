---
name: cpp-hardware-abstraction
description: Use when wrapping registers and vendor HALs in C++ with controlled overhead. Covers zero-cost register access patterns, peripheral RAII wrappers, volatile and memory-ordering discipline, HAL boundary design, mockable hardware seams for host tests. Not for interrupt context rules (see cpp-interrupts-and-dma), RTOS task integration (see cpp-rtos-integration), Linux userspace device access (see cpp-userspace-hardware-access).
---

# Hardware Abstraction and Peripheral Access

## Scope
In: zero-cost register access wrappers in CMSIS style, peripheral RAII wrappers (clock enable, reset, pin mux), where `volatile` belongs and where it does not, the boundary between application code and the vendor HAL, and compile-time or link-time seams that let host tests replace hardware → cpp-mocking-and-test-doubles.
Out (see other skills): ISR context rules and shared-buffer synchronization → cpp-interrupts-and-dma, RTOS task integration → cpp-rtos-integration, Linux device files and ioctl → cpp-userspace-hardware-access, memory region placement → cpp-embedded-project-setup, host test design → cpp-unit-testing.

## Workflow
1. **Choose the access path per peripheral**: vendor HAL for complex stateful protocols (USB, ADC calibration, Ethernet MAC); direct registers for hot paths and simple peripherals (GPIO, UART, timers). Record the choice per peripheral in the BSP notes so reviewers know what "no HAL here" means.
2. **Build register wrappers CMSIS-style**: one `struct` of `volatile` register fields per peripheral, one `reinterpret_cast` from base address, everything else `constexpr` inline methods. The wrapper must compile to the same instructions as hand-written C at `-O2` — verify by diffing assembly for one representative function per access pattern.
3. **Apply volatile discipline**: `volatile` on register accesses only. RAM buffers shared with ISRs or DMA get atomics or cache-maintenance rules instead → cpp-interrupts-and-dma; never "safety" `volatile` on ordinary RAM.
4. **Wrap peripherals as zero-size types**: constructor work (enable peripheral clock, release reset, configure pins) happens once in an explicit `init()` called from board bring-up, not in a global object's dynamic constructor — that fights the static-initialization policy → cpp-embedded-project-setup.
5. **Draw the HAL boundary**: vendor HAL calls appear only in one boundary layer (e.g. `bsp/hal/`); application code includes only project headers. This makes the vendor swappable and the seam mockable.
6. **Choose the mock seam by call context**: compile-time seam (template parameter or `if constexpr` policy type) for code on hot paths or reachable from ISRs; link-time seam (abstract interface plus fake) only for cold configuration paths where one indirect call is irrelevant.
7. **Prove zero cost**: keep a `-O2` assembly comparison for representative wrapper calls in the repo or CI; a wrapper that adds a load, a branch, or a stack frame is redesigned, not documented.
8. **Verify**: the host test build compiles and passes against fakes with no vendor headers present; the target build's assembly matches the raw-register baseline; grep shows vendor HAL symbols only inside the boundary layer.

## Zero-cost register wrapper
```cpp
template <std::uintptr_t Base>
struct Gpio {
    struct Registers {                       // offsets match the reference manual
        std::uint32_t MODER, OTYPER, OSPEEDR, PUPDR;
        std::uint32_t IDR, ODR, BSRR, LCKR, AFR[2];
    };
    static constexpr volatile Registers* r() {
        return reinterpret_cast<volatile Registers*>(Base);
    }
    static constexpr void write(std::uint32_t pin, bool level) {
        r()->BSRR = level ? (1u << pin) : (1u << (pin + 16));  // atomic set/reset
    }
};
inline constexpr Gpio<0x4002_0000u> LED_PORT{};   // zero-size object, no state
static_assert(sizeof(LED_PORT) == 1);             // empty class: 1 byte, no data
```
Prefer `BSRR`-style atomic register writes over read-modify-write of `ODR`; a read-modify-write races any other writer of the same port, including an ISR.

## Volatile and ordering decisions
| Location | Mechanism | Why |
|---|---|---|
| Peripheral register | `volatile` struct field | prevents elision/reordering of MMIO; compiler cannot assume it |
| RAM buffer shared with ISR | `std::atomic` or SPSC ring | `volatile` gives no ordering or atomicity → cpp-interrupts-and-dma |
| RAM buffer shared with DMA | cache maintenance + ownership rules | coherency is a cache problem, not a compiler problem → cpp-interrupts-and-dma |
| Ordering between two MMIO writes | explicit `__DMB()` where the manual demands it | `volatile` orders accesses among themselves, not against other memory |

## HAL boundary and mockable seam
```cpp
// bsp/temperature.hpp — the only header the application sees
template <class Port>
class TemperatureSensor {
    Port port_;
public:
    explicit constexpr TemperatureSensor(Port p) : port_{p} {}
    std::int16_t read_centi() const {           // pure conversion logic, testable
        return (raw_to_millivolts(port_.raw()) - 500) / 10;
    }
};
struct HwPort  { std::uint16_t raw() const; };  // touches ADC registers / HAL
struct FakePort { std::array<std::uint16_t, 8> samples; /* host tests */ };
```
| Seam | Mechanism | Use when |
|---|---|---|
| Compile-time | template policy type, `if constexpr` | hot path, ISR-reachable code, zero overhead required |
| Link-time | abstract interface, fake linked in test build | cold paths, one virtual call acceptable, runtime swapping wanted |

## Rules
- Never call a vendor HAL function outside the boundary layer; application code includes project headers only.
- Never mark a RAM buffer `volatile` to "make it safe"; atomics, rings, or cache maintenance own that concern → cpp-interrupts-and-dma.
- Never do clock-enable or pin-mux work in a global object's constructor; use explicit `init()` from board bring-up so ordering is visible.
- Never let a wrapper allocate, block, or loop waiting on hardware without a timeout parameter.
- Prefer zero-size wrapper types with `constexpr` static methods over per-instance state; the peripheral's state lives in its registers.
- Prefer atomic set/reset registers (BSRR-style) over read-modify-write whenever the hardware offers them.
- Every wrapper must be provably no-overhead at `-O2` versus raw register access; measure, do not assume.

## Done when
- A host test target builds and passes against fakes with no vendor headers on the include path.
- The `-O2` assembly diff for at least one representative function per wrapper shows no extra instructions versus raw-register code.
- `grep` finds vendor HAL symbols only inside the boundary layer; `src/` includes no vendor header.
- No `volatile` qualifier appears on any RAM buffer (grep-verifiable), and every MMIO access goes through a wrapper struct, not an inline `reinterpret_cast` at call sites.
- Each peripheral's access path (HAL versus direct registers) and seam kind (compile-time versus link-time) is recorded in the BSP notes.
