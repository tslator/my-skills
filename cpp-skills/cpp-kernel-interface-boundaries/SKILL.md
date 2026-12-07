---
name: cpp-kernel-interface-boundaries
description: Use when C++ projects must interact with the Linux kernel boundary from userspace. Covers supported kernel interfaces, ABI stability expectations across kernel versions, netlink and ioctl contracts, device-node permissions, when to write C kernel code instead, userspace test tooling for kernel features. Not for in-kernel C++ (out of scope for this area), userspace access mechanics (see cpp-userspace-hardware-access), process and IPC design (see cpp-processes-signals-and-ipc).
---

# Kernel Interface Boundaries

## Scope
In: deciding which kernel interfaces a C++ userspace client may depend on, stability expectations across kernel versions, ioctl and netlink contract design, device-node permissions, deciding when kernel-side changes are required (that work is C and out of scope for this area), userspace test tooling for kernel features.
Out (see other skills): in-kernel code of any language → out of scope for this area; ioctl/sysfs/GPIO access mechanics → cpp-userspace-hardware-access; process, signal, and IPC design → cpp-processes-signals-and-ipc; error taxonomy → cpp-error-handling; socket transport and event loops → cpp-networking-and-async-io; test harness layout → cpp-integration-testing; pipeline matrices → cpp-ci-cd.

## Workflow
1. **Inventory and classify** every kernel interface the project touches using the stability table. Anything that cannot be classified is treated as vendor-pinned until proven otherwise.
2. **Pin what is not stable**: an ioctl from an out-of-tree vendor driver is valid only for the exact kernel it was written against — record kernel version and driver provenance next to the pin in the repository.
3. **Define the contract before the client**: fixed-width structs with an explicit size or version field for ioctls; strict attribute validation for netlink. Use the templates below.
4. **Probe features at runtime, not compile time**: attempt the ioctl, look up the netlink family, or test for the sysfs attribute at startup and degrade gracefully. `LINUX_VERSION_CODE` checks are valid only when the kernel is built together with the app.
5. **Fix device-node access**: udev rule granting a dedicated group with mode `0660`; add a capability only when group membership cannot express the privilege. Never open a world-writable node.
6. **Decide kernel-side needs**: if the feature does not exist, search for an in-tree mechanism first (configfs, an existing netlink family, stable sysfs knobs). If a kernel patch is genuinely needed, that code is C and out of scope for this area — specify the uapi, hand it off, and keep the C++ client and test tooling here.
7. **Build the test tooling**: one small C++ CLI per interface that exercises every command or attribute, dumps state, and reports the kernel's errno verbatim; run it across the kernel-version matrix (oldest and newest supported), QEMU images acceptable → cpp-integration-testing, cpp-ci-cd.
8. **Verify**: every interface is classified and either stable or pinned with provenance; the tooling passes at both ends of the version matrix; no world-writable node is opened.

## Interface stability classes
| Class | Examples | Rule |
|---|---|---|
| In-tree uapi, documented | rtnetlink, configfs, stable sysfs knobs | Depend on freely; the kernel charter forbids breaking existing userspace |
| In-tree but staging or deprecated | legacy wireless extensions, ad-hoc `/proc` knobs | Prefer the modern replacement; document the removal risk if you must use it |
| Vendor out-of-tree driver | vendor ioctls, private `/sys` or `/proc` files | Pin exact kernel version plus driver provenance; re-run the test tooling on every kernel bump |
| Reverse-engineered, undocumented | any | Never ship; prototype only |

Stability is about in-tree vs out-of-tree, not version numbers: in-tree uapi does not break, so a stable interface needs no version pin.

## ioctl contract
```cpp
struct MyReq {
    __u32 size;     // sizeof(MyReq); kernel validates before reading
    __u32 version;  // bumped on ANY layout change
    __u64 value;
};
static_assert(sizeof(MyReq) == 16);
constexpr auto kReq = _IOWR('X', 0x01, MyReq);
```
- Fixed-width kernel types only (`__u32`, `__u64`); never `bool`, `long`, pointers, or floating point in the struct.
- Always check the return and `errno`; `ENOTTY` means the feature is absent — that is your runtime probe signal.
- The kernel's struct is the source of truth; the userspace copy is hand-checked with `static_assert`, never trusted from a vendor header alone.
- If 32-bit userspace may run on a 64-bit kernel, pointer-sized fields break compat32 — avoid them entirely.

## netlink contract
```cpp
// Validate before use; ignore unknown attributes for forward compatibility.
for (auto* a = first_attr(hdr); RTA_OK(a, &len); a = RTA_NEXT(a, &len)) {
    if (a->rta_type >= attrs.size()) continue;  // newer kernel, new attribute: skip
    attrs[a->rta_type].assign(RTA_DATA(a), RTA_PAYLOAD(a));
}
```
- Treat `NLMSG_ERROR` as the error path (it carries the kernel errno); enable `NLM_F_ACK` where the family supports it.
- Dumps use `NLM_F_DUMP` and must handle `NLM_F_DUMP_INTR`: a concurrent change invalidates the dump, so re-dump rather than trusting partial results.
- Skip unknown attributes and enum values instead of rejecting them; that is what keeps old clients alive on newer kernels.

## Device-node permissions
```udev
# /etc/udev/rules.d/99-mydev.rules — group ownership, never world-writable
KERNEL=="mydev*", SUBSYSTEM=="misc", GROUP="myapp", MODE="0660"
```
| Need | Mechanism |
|---|---|
| Ordinary application access | dedicated group via udev rule, app user in the group |
| One narrow privilege | systemd `AmbientCapabilities=` on the service → cpp-linux-services-and-diagnostics |
| Nothing narrower works | run as root — record it as a defect, never the default |

## Rules
- Never write or maintain in-kernel code in this area: kernel-side work is C and out of scope for this area; C++ is for userspace clients and test tooling only.
- Never depend on an out-of-tree or undocumented interface without pinning the exact kernel version and recording the driver provenance beside the pin.
- Never `chmod 666` a device node or ship a udev rule with a world-writable mode.
- Never place `bool`, `long`, pointers, or padding-sensitive layout in an ioctl struct; use fixed-width kernel types and `static_assert` the size.
- Never gate a feature on a compile-time kernel version when a runtime probe (`ENOTTY`, netlink family lookup, sysfs attribute existence) is possible.
- Prefer skipping unknown netlink attributes and enum values over rejecting them.
- Prefer one test-tooling binary per interface, runnable by hand and by CI unchanged.

## Done when
- A table in the repository lists every kernel interface the code touches with its stability class; every vendor-pinned entry names the kernel version and driver provenance.
- Every ioctl struct uses fixed-width types with a `static_assert` on size; every netlink parser validates attributes and skips unknown ones.
- No device node the application opens is world-writable, and the udev rule granting access is version-controlled in the repository.
- The test tooling passes on the oldest and newest supported kernel versions (QEMU images acceptable), with output saved.
- The repository contains no kernel source; kernel-side needs are tracked as external work items with a specified uapi contract.
