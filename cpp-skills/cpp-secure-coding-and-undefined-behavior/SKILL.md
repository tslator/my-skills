---
name: cpp-secure-coding-and-undefined-behavior
description: Use when preventing vulnerabilities and undefined behavior in C++ code. Covers lifetime and dangling references, bounds and container safety, integer overflow and arithmetic, input validation at trust boundaries, initialization rules, concurrency UB, hardened build options interaction. Not for analyzer tool configuration (see cpp-formatting-and-static-analysis), fuzz harnesses (see cpp-fuzz-and-property-testing), artifact integrity controls (see cpp-reproducible-builds-and-supply-chain).
---

# Secure Coding and Undefined Behavior

## Scope
In: source-level techniques that remove undefined behavior and memory-safety vulnerabilities — dangling references and lifetime contracts, container and bounds discipline, integer overflow and signedness, uninitialized reads, concurrency UB categories, and how hardened compiler options interact with those fixes.
Out (see other skills): ownership and smart-pointer design → cpp-raii-and-ownership, container and iterator selection → cpp-containers-and-algorithms, error-propagation contracts → cpp-error-handling, sanitizer flags and report triage → cpp-sanitizers-and-dynamic-analysis, clang-tidy and warning-gate configuration → cpp-formatting-and-static-analysis, fuzz harness construction → cpp-fuzz-and-property-testing, thread and atomic API usage → cpp-concurrency-and-coroutines, signal-handler mechanics → cpp-processes-signals-and-ipc, artifact integrity → cpp-reproducible-builds-and-supply-chain, secret storage → out of scope for this area.

## Workflow
1. **Map trust boundaries**: list every point where external data enters (sockets, files, IPC, argv, environment, deserialized bytes). Every length, count, index, or offset that crosses one is attacker-controlled and must be validated before any arithmetic or indexing. If a boundary cannot be inferred from the code, ask; do not guess.
2. **Audit lifetimes** against the hazard table below. For each `T&`, `T*`, `string_view`, or `span` parameter or member, name the owning object and the scope it must outlive; if you cannot name it, the design is wrong → cpp-raii-and-ownership.
3. **Remove unchecked indexing**: replace `operator[]` driven by external values with `.at()`, `subspan`, or an explicit range check on the same path; audit every iterator or reference that survives a mutation of its container.
4. **Fix integer handling**: validate before narrowing, use `size_t`/`ptrdiff_t` for lengths, check subtractions for underflow and additions for overflow before they happen; never let signed overflow produce a value the program uses.
5. **Force initialization**: every scalar, array, and member is initialized at declaration or in every constructor path; treat uninitialized-read warnings as errors, then confirm with a sanitizer run.
6. **Audit concurrency UB** against the category table: data races, detached-thread access, lock-order inversions, and atomics misuse are defects to remove, not races to tolerate; API selection belongs to cpp-concurrency-and-coroutines.
7. **Enable hardening** in every shipped configuration per the flag table; if a check breaks the performance budget, exempt that target with a written justification instead of dropping the flag project-wide.
8. **Prove the fixes**: hand sanitizer build flags to cpp-sanitizers-and-dynamic-analysis and each boundary parser to cpp-fuzz-and-property-testing; this skill is not done until those runs are clean.
9. **Verify**: sanitizers report zero findings on the test suite, hardening flags appear in the release build file, and every remaining unchecked site carries a documented justification.

## Lifetime hazard classes
| Class | Typical form | Fix |
|---|---|---|
| Reference to destroyed local | `std::string_view f() { std::string s; return s; }` | return by value; never view a local |
| Member view outlives source | `std::span<int> m;` bound to a caller buffer that dies first | store by value, or document the outlives contract on the owner |
| Iterator past mutation | reference kept across `push_back`/`rehash`/`erase` | re-acquire after mutation, or store indices |
| Lambda by-reference escape | `[&]` stored in a `std::function` or thread that outlives the scope | capture by value or `shared_from_this` |
| `this` escape | virtual call or thread start in ctor/dtor | two-phase init; keep ctors non-virtual |
| Static destruction order | global used by another global or a live thread at exit | function-local statics; explicit shutdown order |

## Bounds, integers, and initialization
```cpp
uint32_t n = read_u32(buf);                       // attacker-controlled length
if (n > buf.size() - hdr_size) return err;        // check BEFORE subtracting (no underflow)
std::span data = buf.subspan(hdr_size, n);        // construction fails fast if wrong
int total = a + b;                                // BAD: signed overflow is UB
if (a > std::numeric_limits<int>::max() - b) return err;   // check first
int x{};                                          // never leave a scalar uninitialized
```
- Sizes and counts are `size_t`; offsets and window math are `ptrdiff_t`; `int` lengths at boundaries are a defect.
- Compare like-signed types; cast only after a range check proves the value fits.
- `-ftrapv` is not a production fix (documented unsuitable); detect with UBSan in CI, guard with checks or wider types in code.
- Parse with `std::from_chars`, never `atoi`/`scanf` unchecked: they silently accept overflow or garbage.

## Concurrency UB categories and hardened flags
| Concurrency category | Rule |
|---|---|
| Data race on non-atomic | guard with a mutex or use atomics with an explicit memory order |
| Detached thread touches dead object | prefer `std::jthread`; join before the owner dies |
| Lock-order inversion | two or more locks at once only via `std::scoped_lock` |
| Relaxed atomics as "fast" default | default to seq_cst; weaken only with a measured reason |

| Hardened flag | Effect | Interaction |
|---|---|---|
| `-D_FORTIFY_SOURCE=3` | compile/runtime checks in libc calls | needs `-O1` or higher; keep enabled under LTO |
| `-fstack-protector-strong` | canaries on vulnerable functions | negligible cost; always on |
| `-fstack-clash-protection` | probes stack growth | unavailable on some targets → cpp-cross-compilation |
| `-fcf-protection=full` | control-flow integrity (CET/BTI) | needs target support; test old hardware |
| `-fPIE -pie` | full ASLR for the executable | default on modern distros; verify it was not dropped |
| `_GLIBCXX_ASSERTIONS` | cheap `operator[]`/`substr` checks | release-safe; `.at()` is the portable alternative |
| `-fsanitize=address,undefined,thread` | detection builds | never shipped; separate configuration |

## Rules
- Never index a container with an externally derived value without a range check on the same path.
- Never return or store a reference, pointer, `string_view`, or `span` into storage the holder does not own for the holder's full lifetime.
- Never rely on signed overflow wrapping; `-fwrapv` only for legacy code with a written justification.
- Never mix signed and unsigned in a comparison without an explicit cast after validation.
- Never leave a scalar or member uninitialized on any constructor path.
- Never ship a configuration without the hardening flags; exemptions are per-target and documented.
- Prefer `.at()`, `subspan`, and `from_chars` over unchecked equivalents at every boundary parser.

## Done when
- Trust boundaries are enumerated in the repository and every parser validates all lengths and counts before arithmetic or indexing.
- ASan, UBSan (including signed-integer-overflow), and TSan runs on the test suite report zero findings.
- The release build file contains the hardening flags, or each exemption names the target and reason.
- No uninitialized-read warnings remain under `-Werror`, and no unchecked external index exists without a documented justification.
