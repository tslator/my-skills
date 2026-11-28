---
name: c-binary-hardening
description: Use when configuring a build to resist exploitation. Covers PIE and ASLR, stack protectors, FORTIFY_SOURCE, CFI and stack clash, RELRO and lazy binding, seccomp and sandbox assumptions, hardening versus sanitizer matrices, verifying mitigations on a built binary. Not for source-level input handling (see c-secure-coding), general optimization levels (see c-compiler-linker-usage).
---

# Binary Hardening

## Scope
In: the production hardening flag baseline, what each mitigation costs, and the commands that prove it survived the link step.
Out (see other skills): source-level input handling → c-secure-coding, warning and optimization flags → c-compiler-linker-usage, sanitizer build matrices → c-sanitizers-and-runtime-checks, CI job layout → c-ci-cd, crypto choices → c-crypto-usage, plugin ABI design → c-dynamic-loading-plugins, privilege drop and sandbox lifecycle → c-system-services, c-processes-and-signals.

## Workflow
1. **Confirm the target supports the baseline.** PIE, full RELRO and CFI assume a position-independent, dynamically linked ELF; a static non-PIE binary gets no ASLR at all, so use `-static-pie` when a static image is required.
2. **Apply the baseline to every compile and link line**, defined once in the build so libraries and programs inherit it.
3. **Escalate per threat model, not globally.** `-fstack-protector-all` only for functions that copy untrusted lengths; `-fsanitize=cfi` only when the process loads no untrusted code; `-D_FORTIFY_SOURCE=3` only where GCC 12+ or Clang 15+ is guaranteed.
4. **Keep hardening and sanitizer builds separate.** The hardened release build ships; the sanitizer build never does (see c-sanitizers-and-runtime-checks, c-ci-cd).
5. **Verify each mitigation on the shipped artifact**, not on the flag string, and fail the build when one is missing.
6. **Re-measure the hot path** after CFI, LTO or `-fstack-protector-all`; the cost ladder is a starting point, not a budget.

## Mitigation baseline
| Flag | What it defeats | Typical cost | How to verify |
|---|---|---|---|
| `-fPIE` + link `-pie` | fixed-address gadget chains; makes ASLR apply at all | ~0% | `file prog` says "PIE executable" |
| `-Wl,-z,relro,-z,now` | GOT overwrite after relocation (full RELRO, no lazy binding) | ~0% runtime, slower startup | `readelf -lW prog \| grep GNU_RELRO`, `readelf -dW prog \| grep NOW` |
| `-Wl,-z,noexecstack` | code executed on the stack | 0 | `readelf -lW prog \| grep GNU_STACK` shows `RW`, never `RWE` |
| `-fstack-protector-strong` | stack overflow reaching the saved return address | ~1-2% on string-heavy code | `objdump -dC prog \| grep -c __stack_chk_fail` > 0 |
| `-fstack-protector-all` | the same, in small and leaf functions too | 5-15% on hot paths | canary sites approach `nm --defined-only prog \| grep -c ' [Tt] '` |
| `-D_FORTIFY_SOURCE=2` (or `3`) | unchecked `memcpy`/`printf`/`strcpy` on known-size objects | ~1-2% | `readelf -sW prog \| grep -E '__memcpy_chk\|__printf_chk'` |
| `-fstack-clash-protection` | jumping a guard page with one huge stack probe | ~0 on x86-64; 1-3% on GCC 8 and older aarch64 | `objdump -dC prog \| grep -c 'sub.*rsp'` shows page-sized probes |
| `-flto -fsanitize=cfi` | indirect-call hijacking program-wide (Clang CFI) | ~1-3% | `readelf -sW prog \| grep -c cfi_jt` > 0 (unstripped) |
| `-fcf-protection=full` | ROP/JOP via Intel CET shadow stack and IBT | ~0% with hardware | `readelf -nW prog \| grep X86_FEATURE_1_AND` shows `CET_IBT` |
| `-mbranch-protection=standard` | the same on aarch64 (PAC signing + BTI) | ~1% | `readelf -nW prog \| grep BTI` |
| `-ftrivial-auto-var-init=zero` | uninitialised locals as an info leak or control primitive | ~1-2% | `objdump -dC prog` shows zero stores in prologues |

MSVC equivalents: `/guard:cf`, `/DYNAMICBASE`, `/NXCOMPAT`, `/CETCOMPAT`.

## Cost ladder
Adopt cheapest first: PIE ~0%, full RELRO ~0%, non-exec stack 0%, CET shadow stack ~0% with hardware, `-D_FORTIFY_SOURCE=2` ~1-2%, `-fstack-protector-strong` ~1-2%, `-fsanitize=cfi` ~1-3%, `-fstack-protector-all` 5-15%, `-ftrapv` 10-30%. Benchmark the real workload at the release `-O` level; `-O0` numbers are meaningless (see c-benchmarking). `-fzero-call-used-regs=used-gpr` and `-fno-plt` are optional extras at ~1% each.

## Flags that look like hardening but are not
- `-fno-strict-overflow`: stops GCC inferring `a + 1 > a`, so an overflow check you wrote is not optimized away. Cheap, keep it; it does not make overflow defined, so the fix stays in source (see c-secure-coding).
- `-ftrapv`: traps every signed overflow, checked or not — 10-30% cost, no per-function opt-out, and it misses unsigned wrapping, where most real bugs live. Use `-fsanitize=signed-integer-overflow` in CI instead.
- `-fstack-protector` (plain): covers only functions with character arrays, so an `int` buffer overflow is uncovered. Always use `-fstack-protector-strong`.
- `-D_FORTIFY_SOURCE` without `-O2`: silently does nothing. FORTIFY needs the object size known at compile time; at `-O0`, or once a pointer crosses a function boundary, no `_chk` call is emitted. It is a glibc feature — musl ships no `_chk` symbols, so the check always fails there.
- `readelf -p .comment prog` shows the compiler build, not the flags: use it to confirm the toolchain supports `-D_FORTIFY_SOURCE=3` or `-fhardened`, never to prove a flag was passed.

## CFI, LTO, and dlopen'd plugins
- Clang `-fsanitize=cfi` requires `-flto` and `-fvisibility=hidden`; it turns indirect calls into jump-table range checks, so every function-pointer target must be linked in.
- It rejects callbacks handed to a `dlopen`'d plugin: mark each one `__attribute__((no_sanitize("cfi")))`, or compile that file with `-fno-sanitize=cfi`; never disable CFI tree-wide to make a link pass (see c-dynamic-loading-plugins).
- GCC has no equivalent of Clang CFI; `-fcf-protection=full` only emits CET instructions and the ELF property note, and enforcement comes from the CPU plus kernel.
- Hardware gates: shadow stack needs x86-64 SHSTK plus a kernel with user-space shadow-stack support, PAC/BTI needs ARMv8.3-A or later. The flags are inert without support, so enable them and let the loader decide.

## Verification gate
`checksec --file=./prog` is the quick human read; parse raw tool output in CI, on shared libraries too:
| Check | Command | Pass |
|---|---|---|
| PIE | `file ./prog` | contains "PIE executable" |
| Full RELRO | `readelf -lW ./prog \| grep -q GNU_RELRO` | exit 0 |
| Eager binding | `readelf -dW ./prog \| grep -q NOW` | exit 0 |
| Non-exec stack | `readelf -lW ./prog \| grep GNU_STACK \| grep -q RWE` | exit 1 (no match) |
| Stack canary | `objdump -dC ./prog \| grep -c __stack_chk_fail` | count > 0 |
| FORTIFY | `readelf -sW ./prog \| grep -cE '__(memcpy\|printf\|strcpy)_chk'` | count > 0 |
| CET note | `readelf -nW ./prog \| grep -q CET_IBT` | exit 0 on x86-64 |
| CFG (MSVC) | `dumpbin /headers prog \| findstr Guard` | present |

```bash
#!/bin/sh   # hardening-gate.sh — run on every shipped artifact
fail=0
chk() { eval "$2" || { echo "FAIL: $1"; fail=1; }; }
chk PIE         "file ./prog | grep -q 'PIE executable'"
chk RELRO       "readelf -lW ./prog | grep -q GNU_RELRO"
chk BIND_NOW    "readelf -dW ./prog | grep -q NOW"
chk noexecstack "! readelf -lW ./prog | grep GNU_STACK | grep -q RWE"
chk canary      "objdump -dC ./prog | grep -q __stack_chk_fail"
chk FORTIFY     "readelf -sW ./prog | grep -qE '__(memcpy|printf)_chk'"
exit $fail
```

## The relink trap
- Compile line: `-fstack-protector-strong`, `-D_FORTIFY_SOURCE=2`, `-fstack-clash-protection`, `-fcf-protection=full`, `-mbranch-protection=standard`, `-fsanitize=cfi`.
- Link line: `-pie`, `-Wl,-z,relro,-z,now`, `-Wl,-z,noexecstack`.
- Both lines: `-flto`, and `-fstack-protector-strong` when the compiler driver performs the link — it must see the flag to pull in the canary runtime.
- A rule that compiles with `$(CFLAGS)` and links with a separately built `$(LDFLAGS)` is where flags disappear, and `-fhardened` (GCC 13+) sets the compile-line subset only, so `-Wl,-z,relro,-z,now` is still yours to add. Prove it with `make -n` or `ninja -t commands`, then with the gate on the artifact.

## Hardening versus sanitizers
| | Hardened release build | Sanitizer build |
|---|---|---|
| Ships to production | yes | never |
| Purpose | raise the cost of exploiting a bug that survives | find the bug before release |
| Overhead | 1-3% | 2-5x slower, 2-10x memory |
| Changes the ABI | no | ASan does: interposed `malloc`, redzones, different layout |
| Runtime needed | libc only | `libasan.so` or `-static-libasan`, plus `LD_PRELOAD` for a shared binary |
Build both from one source revision with separate flag variables; a sanitizer build that is also the release build teaches you to ignore both (see c-sanitizers-and-runtime-checks, c-ci-cd).

## Sandbox assumptions
- Hardening flags make exploitation harder; they do not limit what a successful exploit can do. A seccomp filter does, and it is a syscall policy, not a compiler flag.
- Install with `seccomp_init(SCMP_ACT_KILL_PROCESS)` (or `SCMP_ACT_ERRNO` where a denial must be survivable), allow-list only the syscalls needed, call `prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)` first, then `seccomp_load`. A default-allow filter with a few denies is not a sandbox.
- Under systemd, `NoNewPrivileges=yes` with `SystemCallFilter=@system-service` and `ProtectSystem=strict` gets most of the way; the drop-privileges and capability sequence belongs to c-system-services and c-processes-and-signals.

## Rules
- Never claim a mitigation from build flags; read it back out of the artifact.
- Never put a hardening flag on the compile line only, or the link line only.
- Never ship a sanitizer, `-ftrapv`, or blanket `-fstack-protector-all` build; keep those in CI.
- Never enable `-fsanitize=cfi` in a process that `dlopen`s code it does not control, and never mark a whole tree `no_sanitize("cfi")` to make a link pass.
- Never treat `-D_FORTIFY_SOURCE` as a bounds check: known-size objects only, `-O2` or better, glibc only (source-level fixes live in c-secure-coding).
- Never substitute hardening flags for seccomp, capability drops, or privilege separation.
- Never verify a different artifact than the one shipped: same link, same libc, same distro.

## Done when
- The gate reports PIE, GNU_RELRO, BIND_NOW, non-exec stack, canary and `_chk` symbols for every shipped executable and shared library.
- The gate runs in CI and fails the job on any missing mitigation, for every configuration that produces a shipped artifact.
- `make -n` or `ninja -t commands` shows the flags on both compile and link lines.
- A hardened release job and a sanitizer job exist as separate CI configurations, and the sanitizer binary is not installable.
- Measured before/after numbers are recorded for every mitigation costing more than ~1%.
