---
name: cpp-serialization-and-protocol-handling
description: Use when encoding, decoding, validating, and versioning structured data and binary protocols in C++. Covers JSON and binary format library selection, schema evolution and compatibility rules, buffer handling and bounds, endianness and alignment in wire formats, validation on parse. Not for database persistence design (see cpp-database-access-and-persistence), network transport and framing (see cpp-networking-and-async-io), fuzz-based validation testing (see cpp-fuzz-and-property-testing).
---

# Serialization and Protocol Handling

## Scope
In: choosing a serialization library per data role, defining and evolving schemas, encode/decode/validate code for each wire type, buffer bounds and lifetime rules, endianness and alignment in binary formats, parse-time validation and rejection of malformed input.
Out (see other skills): transport, framing, and TLS → cpp-networking-and-async-io; SQL schemas and result mapping → cpp-database-access-and-persistence; corpus-driven parser hardening → cpp-fuzz-and-property-testing; dependency pinning mechanics → cpp-dependency-management; error taxonomy for parse failures → cpp-error-handling; secret handling in config files → out of scope for this area.

## Workflow
1. **Classify each data flow by role**, not by habit: human-editable config or web interchange → JSON; high-rate internal RPC or stored records → a schema-compiled format (protobuf, flatbuffers, cap'n proto); a fixed external spec → hand-written binary against that spec. One flow may need two (JSON at the edge, binary internally).
2. **Pick the library from the selection table** below, then pin it through cpp-dependency-management. Never let two flows silently pick different JSON libraries.
3. **Define the schema before the code**: a `.proto`/`.capnp` file, or for JSON a documented shape plus explicit `to_json`/`from_json` mapping functions. Implicit reflection-based mapping is only acceptable for types that never cross a version boundary.
4. **Write encode, decode, and validate as three named functions per type.** Decode fills a struct or returns an error; validate enforces value constraints (ranges, enum membership, string encoding) separately so trusted re-parses can skip it.
5. **Apply the evolution rules table** the first time a schema ships — compatibility is designed in at v1, not retrofitted at v2. Reserve removed field numbers immediately.
6. **Handle buffers by contract**: every decoder takes `std::span<const std::byte>` (or the library's equivalent), never a raw pointer plus hope; every length field is checked against the remaining bytes before any allocation of that size.
7. **Fix byte order and layout for binary formats**: fixed-width little-endian field-by-field encoding per the code below; never memcpy a struct with padding or native endianness onto the wire.
8. **Test**: round-trip every type, golden byte files for at least one payload per format, truncated/oversized/unknown-field negatives, and an old-payload-into-new-code fixture. Corpus fuzzing of the parser entry point → cpp-fuzz-and-property-testing.
9. **Verify**: the golden files decode bit-identically on every CI platform, negatives are rejected without throwing across API boundaries, and no test allocates more than its documented cap from hostile input.

## Format selection
| Situation | Pick | Why / hazard |
|---|---|---|
| Config files, debug dumps, web interop | nlohmann_json | ergonomic DOM, header-only; parse speed is ordinary — fine below a few MB/s |
| Read-heavy JSON at 100+ MB/s | simdjson | returns views into your buffer: keep the padded input alive as long as the document, and reserve `capacity() + SIMDJSON_PADDING` |
| Cross-language RPC, mature ecosystem | protobuf | unknown fields are preserved on re-serialize; heavier build step (protoc) |
| Read-in-place messages, latency-critical | flatbuffers **or** cap'n proto | flatbuffers needs an explicit `Verifier` pass — unverified buffers are undefined behavior; cap'n proto validates on read but has a heavier C++ toolchain |
| Data stored for years, strict evolution | protobuf or cap'n proto | JSON has no schema enforcement; migration code for stored JSON grows unbounded |
| Fixed third-party wire spec | hand-written codec | the spec is the schema; use the bounds-checked helpers below |

## Schema evolution rules
| Change | Safe? | Rule |
|---|---|---|
| Add a field | yes | new tag/key; readers must default it when absent; never require it |
| Remove a field | yes, once | protobuf: `reserved <number>, <name>;` — a retired number is never reused, ever |
| Change a field's type | no | add a new field, populate both, migrate writers, then retire the old one |
| Add an enum value | conditional | old readers must have an explicit unknown/default path; proto3 closed enums silently map unknowns to the default — treat that as data loss |
| Rename a field | wire-safe, code-unsafe | protobuf keeps the tag; JSON keys are names — rename means accepting both keys for one release |
| Change requiredness | no | never make an optional field required; old writers will produce payloads you now reject |

## Binary wire format rules
```cpp
// Encode: fixed-width little-endian, explicit width, append-only.
void put_u32(std::vector<std::byte>& out, uint32_t v) {
    for (int i = 0; i < 4; ++i)
        out.push_back(std::byte((v >> (8 * i)) & 0xFFu));
}

// Decode: bounds-checked cursor; no alignment assumption on the source.
std::optional<uint32_t> get_u32(std::span<const std::byte>& in) {
    if (in.size() < 4) return std::nullopt;
    uint32_t v = 0;
    for (int i = 0; i < 4; ++i)
        v |= std::uint32_t(in[i]) << (8 * i);
    in = in.subspan(4);
    return v;
}
```
- Every variable-length field is length-prefixed; check `len <= remaining_bytes` **before** `resize(len)`, and cap `len` against a documented per-message maximum so one corrupt length cannot request gigabytes.
- Little-endian on the wire regardless of host; `std::endian::native` never appears in an encoded byte.
- Structs are internal representations only; serialization walks fields, so padding and bit-fields never reach the wire.
- Version the message: a leading magic + version byte (or schema hash) so a decoder can reject a foreign stream instead of misparsing it.

## Rules
- Never place a struct image, native-endian integer, or `long double` on the wire; encode field by field at fixed widths.
- Never allocate from an untrusted length before checking it against the remaining buffer and a hard message cap.
- Never reuse a retired protobuf tag or JSON key; `reserved` is a one-way door.
- Never accept a flatbuffers message without running its verifier first; never retain simdjson views after their backing buffer dies.
- Prefer explicit `from_json` that rejects bad values (out-of-range enums, non-UTF-8, negative counts) over permissive extraction that defers corruption to runtime.
- Prefer one parse path shared by production and tests; no "test-only lenient parser".
- Never let decode errors escape a library boundary as raw exceptions; map them per cpp-error-handling.

## Done when
- Each data flow names its format and library with a one-line rationale, and the library is pinned in the dependency manifest.
- Every wire type has encode, decode, and validate functions, and round-trip tests pass for all of them.
- Negative tests exist and pass for: truncated input, oversized length field, unknown enum value, and unknown field — each rejected with an error, no crash, no unbounded allocation.
- An old-schema payload decodes correctly under the current schema (compatibility fixture in CI).
- Golden byte files decode identically on every CI platform, proving no host-endianness leakage.
- Removed schema fields appear in a `reserved` list or migration note.
