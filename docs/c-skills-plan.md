# Plan: `c-skills` subject area

Status: draft for approval. Source inventory: `docs/c_agent_skills.md`
(76 rows, 9 classifications). Target: **91 skills in 16 classifications** under
`c-skills/` with `c-` slug prefixes.

## Decisions

1. **One subject area.** `check_skills.py` requires every slug reference in a
   `SKILL.md` and every `Depends-on` entry in `taxonomy.csv` to resolve inside
   a single `<subject>-skills/` area. Splitting embedded or kernel work into
   separate areas would make cross-boundary `Not for … (see …)` clauses
   unresolvable, so platform stays a *classification*, never an *area*.
2. **Capability-first classifications.** Reuse the `python-skills`
   classification strings where the work is the same kind
   (`Workflow orchestration`, `Project foundation`, `Testing and quality`),
   because `install_skills.py --group "<Classification>"` makes those strings a
   public interface.
3. **Corrected inventory.** The source doc's 76 rows become 91 after: one merge
   (`Test frameworks and runners` → `c-unit-testing` + `c-cmake`), three
   partitions (`Legacy code and C++ interoperability`,
   `Embedded communication protocols`, `Secure coding`), fifteen additions, and
   the missing orchestrator. Four source rows had no place in the earlier
   draft and are restored here: `c-ci-cd`, `c-documentation`,
   `c-release-and-versioning`, `c-libraries-and-packaging`.
4. **Ship the spine first.** `taxonomy.csv` carries all 91 rows with final
   formula descriptions; only wave 1 is `ready`, the rest are `planned`.
   `planned` rows satisfy slug references without a directory (the
   `web-skills` precedent), so the routing graph is valid from day one.
5. **`Depends-on` stays nearly empty** — the orchestrator plus a handful of true
   prerequisites (`c-fuzz-testing` → `c-sanitizers-and-runtime-checks`,
   `c-embedded-testing` → `c-unit-testing`). Routing is done by
   `Not for … (see slug)`, never by `Depends-on`.

## Validator constraints that shape the taxonomy

- Slugs must start with `c-`; the frontmatter `name` must equal the directory
  name; every description needs `. Covers ` and `. Not for ` clauses.
- Length 60–120 lines per skill. `c-new-project` must be added to
  `ORCHESTRATORS` in `scripts/check_skills.py` (it is exempt from length and
  the full formula).
- The reference scanner treats **any** prose token matching `c-[a-z0-9-]+` as a
  slug, so `c-skills`, `c-ares`, or a generic `c-file` in a `SKILL.md` body
  fails validation. Either avoid such tokens or extend `IGNORE_TOKENS` (the
  python area already does this for `python-docx`).
- The scanner ignores a match that is **embedded in a larger token** (previous
  character is alphanumeric, `.`, `_`, or `-`), which is what keeps compiler
  flags such as `-ffunction-sections`, `--gc-sections`, and `--dynamic-list`
  from being read as slugs. Added while authoring wave 1, when three flags in
  `c-compiler-linker-usage` tripped the check. Consequence: a slug reference
  must start at a token boundary to be validated.
- `install` skips rows whose `Status` is `planned` (reserved slug, no directory
  yet) and prints the count, so the full 91-row spine can ship before the skills
  exist. Rows flip to `ready` only once the directory passes validation.
- `Depends-on` must stay a DAG — the validator rejects cycles, which is what
  stops bidirectional `see` pointers from leaking into prerequisites.
- Write `taxonomy.csv` **without a BOM**. `python-skills/taxonomy.csv` starts
  with one, which silently renames its `Classification` header for naive
  readers; do not copy that.

## Boundary contracts to settle while authoring

Each row below has more than one candidate owner; the description must name the
single owner so adjacent skills never double-trigger.

| Concern | Owners | Split rule |
|---|---|---|
| Concurrency | `c-concurrency-and-atomics`, `c-threads-in-linux`, `c-kernel-synchronization` | portable C11 layer vs pthreads/TLS/affinity vs kernel locking-context rules |
| Interrupts | `c-embedded-interrupts-and-dma`, `c-kernel-interrupts-and-deferred-work` | bare-metal MCU vs Linux kernel — say which in the first words of each description |
| Memory | `c-pointers-and-memory`, `c-memory-constrained-programming`, `c-kernel-memory-and-dma` | allocator and ownership semantics vs static allocation on small targets vs `kmalloc`/`devm_` |
| Diagnosis | `c-debugging`, `c-embedded-debugging`, `c-kernel-debugging-tracing`, `c-performance-tracing` | interactive fault diagnosis vs JTAG/SWD vs ftrace/oops vs perf/eBPF |
| Performance | `c-performance-optimization`, `c-benchmarking`, `c-performance-tracing`, `c-memory-constrained-programming` | methodology vs harness vs OS tooling vs size on MCU |
| Standards | `c-secure-coding`, `c-binary-hardening`, `c-coding-standards`, `c-static-analysis`, `c-undefined-behavior-and-portability` | UB = what the standard forbids; secure coding = adversarial input; hardening = build config; standards = applying MISRA/CERT and documenting deviations; static analysis = tool setup |
| Cross-compilation | `c-cross-compilation`, `c-embedded-project-setup`, `c-kernel-build-and-configuration` | generic toolchain and sysroot vs MCU startup and linker script vs `ARCH`/`CROSS_COMPILE` |
| Packaging | `c-libraries-and-packaging`, `c-release-and-versioning`, `c-dependency-management` | build mechanics and `pkg-config` ownership vs release policy (`abidiff`, semver, reproducible builds) |
| Hardware-in-the-loop | `c-integration-testing`, `c-embedded-testing` | generic integration architecture vs HIL rigs and QEMU/Renode |
| Concurrency model choice | `c-bare-metal-scheduling`, `c-rtos-development`, `c-threads-in-linux` | the decision table lives in `c-concurrency-and-atomics` |

## Boundary with a future cpp-skills area (decided in `my-skills-clm.12`)

`docs/cpp_agent_skills.md` (66 rows) will become `cpp-skills/`. Slug references
cannot cross subject areas — `check_skills.py` resolves references only inside
the area being validated — so the two areas are **independent taxonomies that
must not point at each other**. Decisions:

1. **Infrastructure rows are duplicated per area, not shared.** Build, test,
   quality, and delivery concerns are language-specific in practice (flags,
   frameworks, standards libraries), so both areas own their own row and each
   description scopes itself to its language in the first words:
   `c-cmake`/`cpp-cmake`, `c-meson-ninja`/`cpp-meson-ninja`,
   `c-make-builds`/`cpp-make-builds`, `c-compiler-linker-usage`/
   `cpp-compiler-linker-configuration`, `c-cross-compilation`/
   `cpp-cross-compilation`, `c-libraries-and-packaging`/
   `cpp-libraries-and-package-distribution`, `c-dependency-management`/
   `cpp-dependency-management`, `c-ci-cd`/`cpp-ci-cd`, `c-documentation`/
   `cpp-documentation`, `c-release-and-versioning`/`cpp-release-and-deployment`,
   `c-unit-testing`/`cpp-unit-testing`, `c-code-coverage`/`cpp-coverage`,
   `c-fuzz-testing`/`cpp-property-and-fuzz-testing`, `c-benchmarking`/
   `cpp-benchmarking`, `c-sanitizers-and-runtime-checks`/
   `cpp-sanitizers-and-dynamic-analysis`, `c-static-analysis`/
   `cpp-formatting-and-static-analysis`, `c-coding-standards`/
   `cpp-coding-standards-and-safety`, `c-debugging`+`c-performance-optimization`/
   `cpp-debugging-and-profiling`, `c-embedded-project-setup`/
   `cpp-embedded-project-setup`, `c-embedded-testing`/`cpp-embedded-verification`,
   `c-rtos-development`/`cpp-rtos-integration`, `c-embedded-interrupts-and-dma`/
   `cpp-interrupts-and-dma`, `c-memory-constrained-programming`/
   `cpp-resource-constrained-cxx`, `c-linux-realtime`/`cpp-realtime-execution`,
   `c-peripheral-drivers`/`cpp-hardware-abstraction`, `c-device-access-userspace`/
   `cpp-userspace-hardware-access`, `c-processes-and-signals`+
   `c-inter-process-communication`/`cpp-processes-signals-and-ipc`,
   `c-network-programming`+`c-event-driven-io`/`cpp-networking-and-async-io`,
   `c-system-services`+`c-logging-and-diagnostics`/`cpp-linux-services`,
   `c-embedded-linux-integration`/`cpp-embedded-linux-integration`,
   `c-legacy-c-modernization`/`cpp-legacy-modernization`.
2. **The C ABI seam belongs to c-skills only.** `c-language-interop` is the single
   owner of the C ABI boundary (`extern "C"`, layout-compatible structs,
   ownership across the seam, bindgen/cbindgen/cffi/ISO_C_BINDING/cgo). The C++
   counterpart row ("C and foreign-function interfaces") covers only the C++ side
   of the same call and must say, verbatim: *"The C-side rules for this boundary
   are a separate subject area and are out of scope here."* Never write
   `see c-language-interop` in a cpp skill — it cannot resolve.
3. **c-skills rows that must exclude C++ explicitly** (so the two areas do not
   double-trigger on mixed code): `c-language-practices`, `c-api-design`,
   `c-error-handling`, `c-concurrency-and-atomics`, `c-code-organization`,
   `c-undefined-behavior-and-portability`, `c-dynamic-loading-plugins`, and
   `c-legacy-c-modernization` (C++ interop refactoring is the interop row's job).
   Use the phrasing *"C only; C++-specific guidance is out of scope for this
   area."*
4. **Agreements already reached with the C++ inventory**: the Linux kernel stays C
   (`c-rust-for-linux-interop` and the cpp "Kernel interface boundaries" row both
   say in-kernel C++ is out of scope); `c-kernel-*` rows own all in-kernel work.
5. **When cpp-skills starts**, `check_skills.py` needs its orchestrator slugs in
   `ORCHESTRATORS` (three in the inventory: general-purpose, embedded, Linux
   service) and `cpp-skills` in `IGNORE_TOKENS`; the cpp plan is a separate epic,
   not part of this one.

## Classification map (91 rows)

Origin: `src` = row kept from `docs/c_agent_skills.md`, `new` = addition,
`split` = partition of a source row.

### Workflow orchestration (1)

| Slug | Scope | Origin |
|---|---|---|
| c-new-project | Orchestrates a new C project; profiles: hosted library, CLI tool, firmware, kernel module | new |

### Project foundation (3)

| Slug | Scope | Origin |
|---|---|---|
| c-project-setup | Layout, standard choice, toolchain default, warning baseline, CI hook | src |
| c-build-system-selection | Make vs CMake vs Meson vs autotools decision table | new |
| c-dependency-management | pkg-config discovery, Conan, vcpkg, subprojects, vendoring, CVE triage | src |

### Language foundations (9)

| Slug | Scope | Origin |
|---|---|---|
| c-language-practices | Idiomatic portable C for a chosen standard (C11/C17/C23): declarations, scoping, style | src |
| c-types-and-data-representation | Fixed-width ints, size_t, enums, unions, bitfields, alignment, endianness | src |
| c-pointers-and-memory | Allocation, ownership, lifetimes, pointer arithmetic; leaks, dangling, double free | src |
| c-strings-and-buffers | Bounded string and buffer handling, termination, safe copy/format; wide and UTF-8 subtopic | src |
| c-file-and-stream-io | Portable stdio: text vs binary, buffering, fseeko, tmpfile, paths | new |
| c-numeric-and-floating-point | IEEE-754, fenv, FMA, fast-math hazards, fixed-point, math.h portability | new |
| c-preprocessor-and-macros | Macros, include guards, conditional compilation, feature-test macros | src |
| c-undefined-behavior-and-portability | UB and implementation-defined behavior, overflow, aliasing, compiler differences | src |
| c-windows-msvc-portability | __declspec, calling conventions, CRT differences, MSVC generators, unistd shims | new |

### Program structure (8)

| Slug | Scope | Origin |
|---|---|---|
| c-code-organization | Headers, translation units, linkage, public vs private interfaces | src |
| c-api-design | Minimal stable interfaces, opaque types, versioning, ownership rules | src |
| c-design-patterns | Opaque handles, vtables, state machines, callbacks, object-like modules | src |
| c-data-structures | Lists, ring buffers, hash tables, trees, intrusive containers | src |
| c-error-handling | Return codes, errno conventions, goto unwind, failure propagation | src |
| c-dynamic-loading-plugins | dlopen/dlsym, plugin ABI stability, weak symbols, symbol version maps | new |
| c-language-interop | Exporting a stable C ABI: cbindgen/bindgen, cffi/ctypes, ISO_C_BINDING, cgo | split |
| c-legacy-c-modernization | Characterizing and refactoring legacy C safely | split |

### Concurrency and parallelism (3)

| Slug | Scope | Origin |
|---|---|---|
| c-concurrency-and-atomics | Portable C11 threads.h and stdatomic.h, memory ordering, lock-free intro | src |
| c-threads-in-linux | pthreads, thread-local storage, CPU affinity | src |
| c-linux-realtime | SCHED_FIFO, PREEMPT_RT, CLOCK_MONOTONIC, jitter measurement | new |

### Performance and optimization (3)

| Slug | Scope | Origin |
|---|---|---|
| c-performance-optimization | Profiling methodology, cache behavior, code size, algorithmic fixes | src |
| c-benchmarking | criterion.c / google-benchmark, statistical rigor, CI regression gates | new |
| c-performance-tracing | perf, strace, ltrace, eBPF tooling on running processes | src |

### Build systems (7)

| Slug | Scope | Origin |
|---|---|---|
| c-make-builds | Makefiles: dependency tracking, pattern rules, out-of-tree builds | src |
| c-cmake | Targets, toolchain files, options, install/export, CTest wiring | src |
| c-meson-ninja | Declarative fast builds with Meson and Ninja | src |
| c-autotools-legacy | configure/automake/libtool: consuming and maintaining autotools projects | new |
| c-compiler-linker-usage | GCC/Clang flags, warnings, optimization levels, linker scripts, static vs dynamic | src |
| c-cross-compilation | Cross toolchains, sysroots, target-specific configuration | src |
| c-libraries-and-packaging | Static/shared builds, symbol visibility, soname versioning, pkg-config files | src |

### Testing and quality (6)

| Slug | Scope | Origin |
|---|---|---|
| c-unit-testing | Unity/Check/CMocka/Criterion selection, test structure, property-based checks | src |
| c-mocking-and-test-doubles | Stubs, fakes, function-pointer mocks, CMock, linker --wrap | src |
| c-integration-testing | Module and system interaction tests, file and network fixtures | src |
| c-code-coverage | gcov/lcov, line and branch coverage, thresholds | src |
| c-fuzz-testing | libFuzzer, AFL++, corpus management, seed minimization | src |
| c-sanitizers-and-runtime-checks | ASan/UBSan/TSan/MSan, Valgrind, build configuration | src |

### Quality and standards (8)

| Slug | Scope | Origin |
|---|---|---|
| c-static-analysis | clang-tidy, cppcheck, compiler analyzers, triage and baseline | src |
| c-formatting-and-linting | clang-format, consistent lint rule sets | src |
| c-coding-standards | MISRA C and CERT C application with documented deviations | src |
| c-secure-coding | Bounds, integer errors, format strings, unsafe input handling | split |
| c-binary-hardening | PIE/ASLR/canaries/CFI/_FORTIFY_SOURCE, hardening vs sanitizer builds | new |
| c-crypto-usage | Correct use of OpenSSL/libsodium/mbedTLS: RNG, constant-time, key handling | new |
| c-code-review | Diff review checklist: ownership, bounds, error paths, concurrency | src |
| c-functional-safety | IEC 61508 / ISO 26262 / DO-178C process practices | src |

### Diagnosis and observability (4)

| Slug | Scope | Origin |
|---|---|---|
| c-debugging | GDB, core dumps, backtraces, targeted instrumentation | src |
| c-kernel-debugging-tracing | printk, dynamic debug, ftrace, KGDB, oops analysis | src |
| c-embedded-debugging | JTAG/SWD, OpenOCD, trace, logic analysis | src |
| c-logging-and-diagnostics | Lightweight logging levels, structured fields, assertions | src |

### Linux userspace (8)

| Slug | Scope | Origin |
|---|---|---|
| c-posix-and-syscalls | POSIX APIs, file descriptors, errno reporting | src |
| c-processes-and-signals | fork/exec, lifecycle, signal safety, daemons | src |
| c-inter-process-communication | Pipes, sockets, shared memory, message queues, semaphores | src |
| c-network-programming | TCP/UDP sockets, non-blocking I/O, timeouts | src |
| c-event-driven-io | poll, epoll, io_uring, event-loop structure | src |
| c-device-access-userspace | /dev, sysfs, GPIO/I2C/SPI char devices, UIO, mmap | src |
| c-system-services | systemd units, sd_notify, journald logging | src |
| c-ebpf-programs | BPF C subset, verifier constraints, libbpf/bpftool, CO-RE | new |

### Linux kernel driver model (6)

| Slug | Scope | Origin |
|---|---|---|
| c-kernel-module-basics | Out-of-tree modules, Kbuild, kernel coding style | src |
| c-kernel-build-and-configuration | Kconfig, Kbuild, ARCH and CROSS_COMPILE | src |
| c-kernel-char-devices | file_operations, ioctl, copy_to_user | src |
| c-kernel-platform-drivers | Platform driver binding, device tree, overlays subtopic | src |
| c-kernel-bus-drivers | I2C, SPI, PCI, USB client driver APIs | src |
| c-kernel-subsystem-frameworks | IIO, input, GPIO, regmap, V4L2, network drivers | src |

### Linux kernel runtime (7)

| Slug | Scope | Origin |
|---|---|---|
| c-kernel-interrupts-and-deferred-work | Threaded IRQs, workqueues, tasklets, timers | src |
| c-kernel-memory-and-dma | kmalloc, devm_ resources, DMA mapping, ioremap | src |
| c-kernel-synchronization | Spinlocks, mutexes, RCU, locking-context rules | src |
| c-kernel-power-management-clocks | Runtime PM, suspend/resume, clocks and regulators | src |
| c-kernel-testing | KUnit, kselftest, QEMU-based setups | src |
| c-kernel-contribution-workflow | checkpatch, patch submission, LKML etiquette | src |
| c-rust-for-linux-interop | Where Rust drivers coexist with C subsystems, binding boundaries | src |

### Embedded foundations (6)

| Slug | Scope | Origin |
|---|---|---|
| c-embedded-project-setup | Bare-metal or RTOS layout, startup code, linker script, toolchain | src |
| c-microcontroller-fundamentals | Memory maps, registers, volatile, clocks, reset and boot | src |
| c-memory-constrained-programming | Stack and heap budgets, static allocation, code size | src |
| c-bare-metal-scheduling | Superloops, state machines, cooperative schedulers | src |
| c-rtos-development | FreeRTOS or Zephyr tasks, queues, semaphores, timing | src |
| c-low-power-design | Sleep modes, wake sources, power-aware peripheral control | src |

### Embedded hardware and product (9)

| Slug | Scope | Origin |
|---|---|---|
| c-peripheral-drivers | GPIO, UART, SPI, I2C, ADC, timers behind a thin HAL | src |
| c-embedded-interrupts-and-dma | ISR design, critical sections, DMA transfers | src |
| c-embedded-fieldbus-serial | CAN, Modbus, custom UART framing, bus timing | split |
| c-embedded-usb | Device stacks, class drivers, FunctionFS on Linux targets | split |
| c-constrained-network-protocols | MQTT-SN, CoAP on constrained links | split |
| c-nvm-and-storage-embedded | Flash/EEPROM/FRAM, wear leveling, power-loss-safe storage | new |
| c-bootloaders-and-firmware-update | Image format, verification, dual-slot update and rollback | src |
| c-embedded-testing | Host-based tests, QEMU/Renode simulators, hardware-in-the-loop | src |
| c-embedded-linux-integration | Yocto and Buildroot recipes and images | src |

### Delivery and release (3)

| Slug | Scope | Origin |
|---|---|---|
| c-ci-cd | Pipelines for build, test, analysis, release | src |
| c-release-and-versioning | Semver, ABI compatibility checks with abidiff, reproducible builds | src |
| c-documentation | Doxygen, man pages, kernel-doc, developer guides | src |

**Total: 91 rows across 16 classifications.** Largest group 9, smallest 1 (the
orchestrator); no group exceeds python-skills' per-group ceiling of 9.

## Waves

Every slug appears in exactly one wave. Wave 0 makes the whole graph valid;
waves 1–9 turn `planned` rows into `ready` skills. Each wave is a bead; each
skill inside a wave is a child bead so authoring is individually claimable.

| Wave | Theme | Skills |
|---|---|---|
| 0 | Spine: `taxonomy.csv` (91 rows, final formula descriptions), `check_skills.py` (`ORCHESTRATORS`, `IGNORE_TOKENS`), README bullet | 0 |
| 1 | Portable core | c-project-setup, c-build-system-selection, c-language-practices, c-types-and-data-representation, c-pointers-and-memory, c-strings-and-buffers, c-preprocessor-and-macros, c-undefined-behavior-and-portability, c-error-handling, c-code-organization, c-compiler-linker-usage, c-unit-testing |
| 2 | Build and delivery | c-dependency-management, c-cmake, c-make-builds, c-meson-ninja, c-autotools-legacy, c-cross-compilation, c-libraries-and-packaging, c-ci-cd |
| 3 | Testing, diagnosis, performance | c-sanitizers-and-runtime-checks, c-fuzz-testing, c-code-coverage, c-mocking-and-test-doubles, c-integration-testing, c-debugging, c-logging-and-diagnostics, c-performance-optimization, c-benchmarking, c-performance-tracing |
| 4 | Quality and standards | c-static-analysis, c-formatting-and-linting, c-coding-standards, c-secure-coding, c-binary-hardening, c-crypto-usage, c-code-review, c-functional-safety |
| 5 | Structure, concurrency, remaining foundations | c-api-design, c-design-patterns, c-data-structures, c-dynamic-loading-plugins, c-language-interop, c-legacy-c-modernization, c-concurrency-and-atomics, c-threads-in-linux, c-linux-realtime, c-file-and-stream-io, c-numeric-and-floating-point, c-windows-msvc-portability, c-documentation, c-release-and-versioning |
| 6 | Linux userspace | c-posix-and-syscalls, c-processes-and-signals, c-inter-process-communication, c-network-programming, c-event-driven-io, c-device-access-userspace, c-system-services, c-ebpf-programs |
| 7 | Linux kernel | c-kernel-module-basics, c-kernel-build-and-configuration, c-kernel-char-devices, c-kernel-platform-drivers, c-kernel-bus-drivers, c-kernel-subsystem-frameworks, c-kernel-interrupts-and-deferred-work, c-kernel-memory-and-dma, c-kernel-synchronization, c-kernel-power-management-clocks, c-kernel-testing, c-kernel-contribution-workflow, c-rust-for-linux-interop, c-kernel-debugging-tracing |
| 8 | Embedded | c-embedded-project-setup, c-microcontroller-fundamentals, c-memory-constrained-programming, c-bare-metal-scheduling, c-rtos-development, c-low-power-design, c-peripheral-drivers, c-embedded-interrupts-and-dma, c-embedded-fieldbus-serial, c-embedded-usb, c-constrained-network-protocols, c-nvm-and-storage-embedded, c-bootloaders-and-firmware-update, c-embedded-testing, c-embedded-linux-integration, c-embedded-debugging |
| 9 | Orchestrator and close-out | c-new-project |

Wave 1 is the set an agent needs for *any* hosted C task and closes the most
referenced boundaries; nothing later can be written without it. Waves 2–5 are
hosted-C complete (49 skills) — a shippable subject area on its own. Waves 6–8
are platform domains and can be reordered or dropped by demand without breaking
the hosted core. The orchestrator is last because its Profiles section names
skills that must already exist.

## Per-skill recipe

1. Create `c-skills/<slug>/SKILL.md` from `SKILL_TEMPLATE.md`.
2. Copy the frontmatter `description` verbatim from the taxonomy
   `Brief description` column (it already follows the formula).
3. Write the `Out (see other skills):` line first — it is the contract with the
   adjacent skills named in the boundary table above.
4. 60–120 lines. If a section needs more, split and link both ways.
5. Cross-references by slug only; check every `c-` token in prose against the
   taxonomy before committing.
6. Flip the row `planned` → `ready`, then run `python3 scripts/check_skills.py`.

## Acceptance

- `python3 scripts/check_skills.py` passes with `c-skills/` present.
- `python3 scripts/install_skills.py install --subject c --dry-run` lists the
  `ready` slugs; `--group "Language foundations"` resolves the new group.
- `python3 scripts/install_skills.py catalog` includes the area in
  `dist/catalog/index.json`.
- README § Current subject areas lists `c-skills/` with the final count.
- No `planned` row is referenced by a `ready` skill in a way that leaves a
  dangling `see` pointer once the wave is flipped.

## Recorded subtopics (not separate skills)

Wide/multibyte and UTF-8 handling → `c-strings-and-buffers`. Board bring-up and
pinmux → `c-embedded-project-setup`. Device-tree overlays →
`c-kernel-platform-drivers`. Man pages and kernel-doc → `c-documentation`.
SBOM and CVE triage for vendored code → `c-dependency-management`. Test
framework selection → `c-unit-testing`; CTest wiring → `c-cmake`.

## Out of scope for v1

Implementing cryptographic primitives (usage only, see `c-crypto-usage`);
formal verification and model checking; VHDL/hardware design; Windows kernel
drivers; distro packaging (Debian/CPack recipes); proprietary vendor SDKs.

## Progress log

| Wave | Bead | State | Notes |
|---|---|---|---|
| 0 Spine | `clm.1` | done | 91-row `taxonomy.csv`, validator and installer changes, README bullet |
| 1 Portable core | `clm.2` | done | 12 skills authored and `ready`; `check_skills.py` OK |
| 2 Build and delivery | `clm.3` | done | 8 skills authored and `ready`; Makefile content executed in a scratch project |
| 3 Testing/diagnosis | `clm.4` | done | 10 skills authored and `ready`; `check_skills.py` OK |
| 4 Quality/standards | `clm.5` | done | 8 skills authored and `ready`; `check_skills.py` OK |
| 5 Structure/concurrency | `clm.6` | done | 14 per-skill beads `clm.6.1`–`clm.6.14`; cpp-boundary sentence added to the 8 rows that require it |
| 6 Linux userspace | `clm.7` | done | 8 skills authored and `ready`; expanded into per-skill beads `clm.7.1`–`clm.7.8` |
| 7 Linux kernel | `clm.8` | done | 14 skills authored and `ready`; expanded into per-skill beads `clm.8.1`–`clm.8.14` |
| 8 Embedded | `clm.9` | done | 16 skills authored and `ready`; expanded into per-skill beads `clm.9.1`–`clm.9.16` |
| 9 Orchestrator | `clm.10` | done | `c-new-project` authored last, once the rows it composes exist; `c-concurrency-and-atomics` row flip caught here |

Also closed: `clm.12` (cpp-skills boundary decision, recorded above).
