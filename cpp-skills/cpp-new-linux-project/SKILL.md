---
name: cpp-new-linux-project
description: Use when the user asks to create a new C++ Linux application or service. Orchestrates Linux interfaces, service integration, testing, packaging, CI, and deployment through shared platform decisions. Not for bare-metal firmware (see cpp-new-embedded-project), generic libraries and tools (see cpp-new-project).
Depends-on: cpp-project-setup; cpp-linux-services-and-diagnostics; cpp-integration-testing; cpp-ci-cd; cpp-release-and-deployment
---

<!-- skill-type: orchestrator -->

# New C++ Linux Application or Service (Orchestrator)

## Scope
In: collect Linux platform inputs once, apply sub-skills in dependency order, verify
the result on a real Linux service environment, report decisions and owners.
Out (see sub-skills): all content detail — layout, CMake files, unit files, IPC code,
test harnesses, pipeline config, packaging, install layouts — owned by the sub-skills.

## Workflow
1. **Collect inputs once** (sub-skills must not re-ask these):
   - Application form: interactive application vs daemon/service. A daemon implies the
     full service-integration path in step 2; an application may skip the unit-file and
     health-surface work only if the user confirms no supervision need.
   - Init system: systemd (default on general-purpose distros) vs other init, which
     replaces the systemd half of cpp-linux-services-and-diagnostics with
     supervisor-contract wiring; record which supervisor.
   - IPC needs: none / D-Bus / Unix sockets / shared memory / signals. This decision
     gates which Linux-interface skills run and how (see transport table).
   - Networking: none / client / server / both; TLS requirement.
   - Targets: distros and versions, or an embedded-Linux image name and board.
   - Packaging format: distro package (deb/rpm), OCI image, or raw prefix install.
   - Cross-compilation: needed when the build host differs from any target or for an
     embedded-Linux image.
   Ask for what cannot be inferred in a single round; state defaults applied.
2. **Apply base sub-skills in this order** (tools and content owned by each sub-skill):
   1. cpp-project-setup — layout, C++ standard baseline, compiler and warning policy
   2. cpp-cmake — target-based build, install/export rules the packaging step consumes
   3. cpp-posix-resource-wrappers — decide the RAII handle layer (fd wrappers, mmap/shm
      lifetimes, errno-to-error mapping) **before any raw fd or signal code is written**
   4. cpp-processes-signals-and-ipc — only per the IPC decision: signal handling and
      the self-pipe pattern for daemons, the selected transport for IPC
   5. cpp-networking-and-async-io — only when networking exists: socket/event-loop or
      coroutine model, timeouts, TLS library choice
   6. cpp-linux-services-and-diagnostics — unit file, sd_notify readiness, journald
      logging, core-dump and health surfaces
   7. cpp-unit-testing then cpp-integration-testing — unit tests for logic; integration
      harness that starts the real binary against fakes and the systemd contract
   8. cpp-ci-cd — pipeline running build, tests, sanitizers, container/VM smoke test
   9. cpp-release-and-deployment — install layout and prefixes, packaging per the chosen
      format, update and rollback procedure
   Ordering rationale: the RAII layer precedes all OS-interface code so no raw-handle
   code is later rewritten; service integration precedes integration testing so the
   harness tests the supervised form; CI references only locally passing gates;
   deployment consumes the install rules cpp-cmake established.
3. **Apply overlays as required by step-1 inputs** (base remains required):
   - Embedded-Linux target: add cpp-embedded-linux-integration (image integration,
     runtime-library constraints) and cpp-cross-compilation (sysroot, host-vs-target
     tool split); CI and deployment verify on the target image, not the host.
   - Device access (GPIO/I2C/SPI/ioctl/sysfs): add cpp-userspace-hardware-access.
   - Clients of kernel features (netlink, new ioctls, kernel-ABI-sensitive paths):
     consult cpp-kernel-interface-boundaries before designing the interface.
4. **Verify**: clean clone → documented setup commands → build → `install` into a
   staging prefix → service starts and reports readiness under systemd in a container
   or VM (or the named supervisor) → tests pass → logs reach journald and the health
   surface answers. Mark any gate the target cannot run as not applicable with the
   reason and the substituted verification.
5. **Report** the shared decisions (form, init, IPC transport, networking, targets,
   packaging, cross-compilation), which sub-skills were applied or skipped and why,
   unavailable gates, and blocked handoffs.

## Shared platform decisions
Each row is decided once in step 1 and consumed unchanged by later steps.
| Decision | Options | Primary consumers |
|---|---|---|
| App form | application / daemon | cpp-linux-services-and-diagnostics, cpp-release-and-deployment |
| Init system | systemd / other supervisor | cpp-linux-services-and-diagnostics, cpp-integration-testing |
| IPC transport | none / D-Bus / Unix socket / shm / signals | cpp-processes-signals-and-ipc, cpp-posix-resource-wrappers |
| Networking | none / client / server; TLS y/n | cpp-networking-and-async-io, cpp-ci-cd |
| Targets | distro list or embedded image | cpp-cross-compilation, cpp-embedded-linux-integration, cpp-ci-cd |
| Packaging | distro package / OCI image / raw prefix | cpp-release-and-deployment, cpp-cmake |
| Cross-compilation | yes / no | cpp-cross-compilation, cpp-ci-cd |

## Transport selection pointer
Choose the IPC transport in step 1 by consumer and contract, not habit: D-Bus for
desktop/system service contracts, Unix sockets for local streams between unrelated
processes, shared memory for high-throughput bulk data, plain signals only for
lifecycle notification. Selection rules and signal-safety constraints belong to
cpp-processes-signals-and-ipc; handle lifetimes to cpp-posix-resource-wrappers.

## Rules
- Never duplicate sub-skill content (unit-file text, CMake snippets, CI YAML, wrapper
  code) beyond what the sub-skills prescribe; inputs from step 1 are never re-asked.
- Never spawn raw fd, mmap, or signal-handler code before the cpp-posix-resource-wrappers
  decision in step 2.3; all OS handles go through the chosen RAII layer.
- In-kernel work is out of scope for this area; when cpp-kernel-interface-boundaries
  concludes kernel code is required, stop and report the boundary instead of writing it.
- If a base or overlay skill is unavailable, stop at that ownership boundary and report
  the blocked handoff instead of inventing its content.

## Done when
- A fresh clone builds, installs into a staging prefix, and passes tests with only the
  documented commands.
- The daemon (if any) starts under systemd in a container or VM, reports readiness,
  and its logs and health surface are observable.
- Every shared decision from step 1 is recorded with its consuming skills; overlays
  applied are named; skipped base steps carry the input that justified skipping them.
- Every generated artifact traces to a sub-skill step; nothing was invented ad hoc.
