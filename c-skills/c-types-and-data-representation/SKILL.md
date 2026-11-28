---
name: c-types-and-data-representation
description: Use when choosing or reviewing types and low-level data layout. Covers fixed-width integers, size_t and ptrdiff_t, enums, structs, unions, bitfields, alignment, padding, and endianness. Not for allocation and ownership (see c-pointers-and-memory), floating-point behavior (see c-numeric-and-floating-point), integer overflow as undefined behavior (see c-undefined-behavior-and-portability).
---

# Types and Data Representation

## Scope
In: integer type selection (stdint.h vs int/long vs size_t), signedness policy, enum design, struct layout and padding, compile-time layout checks, bitfields, unions and type punning, alignment attributes, endianness and explicit serialization.
Out (see other skills): allocation and ownership → c-pointers-and-memory, floating-point behavior → c-numeric-and-floating-point, integer overflow as undefined behavior → c-undefined-behavior-and-portability, buffer sizing and length-pair APIs → c-strings-and-buffers, wire protocol framing and CRC → c-embedded-fieldbus-serial, FFI layout contracts → c-language-interop, error-code type choices → c-error-handling.

## Workflow
1. **Classify each value by role**, then pick its type from the table below: index/count, difference, storage width, protocol field, or internal counter.
2. **Fix signedness at the API boundary.** Sizes and counts are `size_t`; anything that can be negative or counts downward is signed.
3. **Model closed sets with enums** and the sentinel-count idiom; keep flag masks in `uint32_t`, never in enums.
4. **Pin layout where it is observable** (shared memory, FFI, on-flash records): order members by descending alignment and add the layout check below.
5. **Serialize field by field** through the byte-order helpers; never write a struct image to a file or wire.
6. **Verify**: compiles clean under `-Wall -Wextra -Wconversion`; every layout check is a compile-time assert; an encode/decode round-trip test passes against a byte-exact golden buffer.

## Choosing integer types
| Role | Type | Why |
|---|---|---|
| Index, count, buffer size | `size_t` | Matches what objects can hold; no truncation on 64-bit |
| Pointer or index difference | `ptrdiff_t` | Signed by construction |
| On-disk, on-wire, fixed width | `uint8_t`..`uint64_t` | Exact width, no surprises across compilers |
| Need at least N bits, speed matters | `int_leastN_t` / `int_fastN_t` | Portability floor without over-constraining |
| Local loop counter, provably small | `int` | Cheapest; fine while the bound is obvious |
| Return that can mean "not found" | signed (`int64_t`/`long`) | A negative sentinel needs a signed type |

- Avoid `int`, `long`, `short` in interfaces and persistent records: their widths vary. `long` is 32-bit on Windows x86-64 and 64-bit on Linux — a classic ABI trap.
- Format portably with `inttypes.h` macros (`PRId64`, `SCNu32`).
- `char` is for character data only; its signedness is implementation-defined, so use `int8_t` or `uint8_t` for numeric storage.

## Signedness policy
- Prefer unsigned for bit patterns, masks, and modular arithmetic; prefer signed for quantities that can go negative and for loops that count downward (an unsigned `for (i = n - 1; i >= 0; i--)` never terminates).
- Never mix signed and unsigned in a comparison: the usual arithmetic conversions promote to unsigned and turn negative values into huge ones. Treat `-Wsign-compare` and `-Wconversion` warnings as defects.
- In APIs, sizes and counts in are `size_t`; error returns stay negative `int` per c-error-handling. Do not invent `ssize_t`-style returns in portable code — that type is POSIX, not standard C.

## Enums as closed sets
```c
typedef enum { DIR_LEFT, DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_COUNT } dir_t;
_Static_assert(DIR_COUNT <= UINT8_MAX, "dir fits a byte");
```
- The sentinel-count idiom (`X_COUNT` as the last enumerator) gives a stable array size and a range check.
- An enum's width and signedness are implementation-defined: never store or transmit the enum itself. Persist it as a fixed-width integer and map values explicitly on decode, rejecting anything outside the set.
- Bit flags are not an enum: use `uint32_t` constants so `|` and `&` stay well-defined.

## Struct layout and layout checks
- The compiler inserts padding to satisfy each member's alignment. Order members by **descending alignment** (pointers and 64-bit first, bytes last) to minimize holes.
- Layout is not part of the language contract. Where it is observable, pin it:
```c
_Static_assert(offsetof(packet_t, seq) == 4 && sizeof(packet_t) == 12,
               "packet layout fixed by the record format");
```
- Never cast a byte buffer to a struct pointer to "parse" it: alignment and padding are not guaranteed. Copy fields out instead.

## Bitfields
- Allocation order, signedness, and bit order within a unit are implementation-defined: two compilers may pack the same bitfield struct differently.
- Acceptable for internal flag storage; never acceptable in a serialized or hardware-mapped struct. There, use explicit masks and shifts on a `uint32_t` so the bytes are agreed, not inferred.

## Unions and type punning
- Reading a union member you did not write is type punning: common, but only loosely specified, and the pointer-cast equivalent is strict aliasing UB (see c-undefined-behavior-and-portability).
- Reinterpret bytes portably with `memcpy`, which compilers optimize down to a register move:
```c
uint32_t u; memcpy(&u, buf, sizeof u);   /* bytes -> value */
memcpy(buf, &u, sizeof u);               /* value -> bytes */
```

## Endianness and serialization
- Host order is not network order. Convert with the `<endian.h>` helpers (`htobe32`, `le16toh`, ...) or open-coded shifts; pick one style per project and stay with it.
- Serialization is explicit: fixed field order, fixed widths, one agreed byte order, no padding. A struct dump embeds padding, alignment, and implementation-defined layout, so it breaks the moment a second compiler or generation reads it.
```c
void put_be32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)(v >> 24); p[1] = (uint8_t)(v >> 16);
    p[2] = (uint8_t)(v >> 8);  p[3] = (uint8_t)v;
}
```
- Every serializer gets a round-trip test plus a golden byte buffer, so a layout change fails the build instead of a field deployment.

## Alignment
- Query with `_Alignof`/`alignof`, request with `_Alignas`/`alignas` (C11 and C23 spellings). Over-aligned types (SIMD vectors) need aligned storage; allocating them is covered by c-pointers-and-memory.
- Unaligned access is UB: it faults or crawls on ARM and RISC-V and silently works on x86, which hides the bug until the port.

## Rules
- Never use `int`/`long` for persistent records, wire fields, or API sizes; use fixed-width types or `size_t`.
- Never write a struct image to disk, wire, or shared memory; serialize field by field with an explicit byte order.
- Never reinterpret object bytes through a cast; use `memcpy` or the endian helpers.
- Never put bitfields in an externally visible layout; use masks and shifts there.
- Never rely on enum width or signedness across a boundary; store enums as fixed-width integers.
- Every externally fixed layout must carry a `_Static_assert` using `offsetof` and `sizeof`.
- Build with `-Wall -Wextra -Wconversion -Wsign-compare`; treat signed/unsigned mixing as a defect.

## Done when
- Every integer in the public interface has a role-matched type (no bare `int`/`long` in APIs or records).
- All externally fixed structs pass their `_Static_assert` layout checks at compile time.
- Encode/decode round-trips byte-exactly against a golden buffer.
- Clean compile with `-Wall -Wextra -Wconversion` and no signed/unsigned comparison warnings.
