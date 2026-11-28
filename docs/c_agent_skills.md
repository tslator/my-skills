# C Programming Agent Skills Collection

Atomic, focused skills grouped by classification. Each row is one skill.

| Classification | Skill | Brief description |
|---|---|---|
| Language foundations | C language practices | Write idiomatic, portable C using a chosen standard (C11/C17/C23), including declarations, scoping, and style conventions. |
| Language foundations | Types and data representation | Use fixed-width integers, size_t, enums, structs, unions, bitfields, alignment, padding, and endianness correctly. |
| Language foundations | Pointers and memory management | Manage allocation, ownership, lifetimes, and pointer arithmetic; avoid leaks, dangling pointers, and double frees. |
| Language foundations | Strings and buffers | Handle strings and buffers with explicit bounds, safe copy/format functions, and correct termination. |
| Language foundations | Undefined behavior and portability | Recognize undefined and implementation-defined behavior, integer overflow, aliasing, and compiler or platform differences. |
| Language foundations | Preprocessor and macros | Use macros, include guards, conditional compilation, and feature-test macros without introducing hazards. |
| Language foundations | Error handling | Design return-code and errno conventions, cleanup paths (goto unwind), and consistent failure propagation. |
| Design and structure | Code organization | Structure headers, translation units, linkage, and public vs. private interfaces. |
| Design and structure | API design | Design stable, minimal library interfaces with opaque types, versioning, and clear ownership rules. |
| Design and structure | Design patterns in C | Apply patterns such as opaque handles, vtables/function-pointer tables, state machines, callbacks, and object-like modules. |
| Design and structure | Data structures | Implement and select lists, ring buffers, hash tables, trees, and intrusive containers. |
| Design and structure | Concurrency and synchronization | Use threads, mutexes, atomics, memory ordering, and lock-free techniques correctly. |
| Design and structure | Performance optimization | Profile and optimize for speed, memory, cache behavior, and code size. |
| Build tools | Make-based builds | Write and maintain Makefiles with dependency tracking, pattern rules, and out-of-tree builds. |
| Build tools | CMake | Configure C projects with CMake targets, toolchain files, options, and install/export rules. |
| Build tools | Meson and Ninja | Configure fast, declarative builds with Meson and Ninja. |
| Build tools | Compiler and linker usage | Select GCC/Clang flags, warnings, optimization levels, linker scripts, and static vs. dynamic linking. |
| Build tools | Cross-compilation | Set up cross toolchains, sysroots, and target-specific build configuration. |
| Build tools | Libraries and packaging | Build static/shared libraries, manage symbol visibility and versioning, and produce pkg-config files. |
| Build tools | Dependency management | Vendor, find, and pin third-party C libraries using pkg-config, Conan, vcpkg, or subprojects. |
| Build tools | Project setup | Establish C project layout, toolchain, and baseline build configuration. |
| Testing | Unit testing | Test functions and modules in isolation using frameworks such as Unity, Check, CMocka, or Criterion. |
| Testing | Mocking and test doubles | Replace dependencies with stubs, fakes, and link-time or function-pointer mocks (e.g., CMock, --wrap). |
| Testing | Integration testing | Test module and system interactions, including file, network, and hardware-in-the-loop setups. |
| Testing | Test frameworks and runners | Select, configure, and integrate test frameworks with build systems and CTest. |
| Testing | Code coverage | Measure line and branch coverage with gcov/lcov and set coverage thresholds. |
| Testing | Fuzz testing | Find input-handling defects using libFuzzer, AFL++, and corpus management. |
| Testing | Sanitizers and runtime checks | Use ASan, UBSan, TSan, MSan, and Valgrind to detect memory, undefined behavior, and race errors. |
| Testing | Debugging | Diagnose faults with GDB, core dumps, backtraces, and targeted instrumentation. |
| Quality and safety | Static analysis | Apply clang-tidy, cppcheck, and compiler analyzers to find defects early. |
| Quality and safety | Formatting and linting | Enforce style with clang-format and consistent lint rules. |
| Quality and safety | Coding standards | Apply MISRA C, CERT C, or project rules and manage documented deviations. |
| Quality and safety | Secure coding | Prevent buffer overflows, integer errors, format-string flaws, and unsafe input handling. |
| Quality and safety | Code review | Review C code for ownership, bounds, error paths, and concurrency issues. |
| Embedded | Embedded project setup | Establish bare-metal or RTOS project structure, startup code, linker scripts, and toolchain. |
| Embedded | Microcontroller fundamentals | Work with memory maps, registers, volatile, clocks, reset, and boot sequences. |
| Embedded | Peripheral drivers | Write GPIO, UART, SPI, I2C, ADC, and timer drivers with clear hardware abstraction. |
| Embedded | Interrupts and DMA | Implement interrupt handlers, critical sections, and DMA transfers safely. |
| Embedded | RTOS development | Use FreeRTOS or Zephyr tasks, queues, semaphores, and timing correctly. |
| Embedded | Bare-metal scheduling | Structure superloops, state machines, and cooperative schedulers. |
| Embedded | Memory-constrained programming | Control stack and heap use, static allocation, and code size on small targets. |
| Embedded | Bootloaders and firmware update | Design bootloaders, image formats, verification, and safe update/rollback. |
| Embedded | Embedded communication protocols | Implement CAN, Modbus, MQTT-SN, USB, and custom serial framing. |
| Embedded | Low-power design | Use sleep modes, wake sources, and power-aware peripheral control. |
| Embedded | Embedded debugging | Use JTAG/SWD, OpenOCD, GDB, trace, and logic analysis. |
| Embedded | Embedded testing | Use host-based tests, simulators (QEMU, Renode), and hardware-in-the-loop. |
| Embedded | Embedded Linux integration | Integrate C applications into Yocto or Buildroot images and recipes. |
| Embedded | Functional safety | Support safety-critical development per IEC 61508, ISO 26262, or DO-178C practices. |
| Linux userspace | POSIX and system calls | Use POSIX APIs, file descriptors, system calls, and error reporting correctly. |
| Linux userspace | Processes and signals | Manage fork/exec, process lifecycle, signal handling, and daemons. |
| Linux userspace | Inter-process communication | Use pipes, sockets, shared memory, message queues, and semaphores. |
| Linux userspace | Network programming | Build socket-based clients and servers with TCP/UDP and non-blocking I/O. |
| Linux userspace | Event-driven I/O | Use poll, epoll, io_uring, and event loops for scalable I/O. |
| Linux userspace | Threads in Linux | Use pthreads, thread-local storage, and CPU affinity in userspace programs. |
| Linux userspace | Device access from userspace | Access hardware through /dev, sysfs, GPIO, I2C, SPI, UIO, and memory mapping. |
| Linux userspace | System services | Write systemd units, daemons, and logging integration for C services. |
| Linux userspace | Performance tracing | Use perf, strace, ltrace, and eBPF tools to analyze C programs. |
| Linux kernel | Kernel module basics | Build, load, and unload out-of-tree modules; apply kernel coding style and Kbuild. |
| Linux kernel | Kernel build and configuration | Configure and build kernels using Kconfig, Kbuild, and cross-compilation. |
| Linux kernel | Character device drivers | Implement file operations, ioctl, and user/kernel data transfer. |
| Linux kernel | Platform drivers and device tree | Write platform drivers and bind them to hardware via device tree. |
| Linux kernel | Bus drivers | Develop I2C, SPI, PCI, and USB client drivers with the relevant subsystem APIs. |
| Linux kernel | Interrupts and deferred work | Use threaded IRQs, workqueues, tasklets, and timers. |
| Linux kernel | Kernel memory and DMA | Use kmalloc, devm_ resources, DMA mapping, and ioremap properly. |
| Linux kernel | Kernel synchronization | Apply spinlocks, mutexes, RCU, atomics, and correct locking context rules. |
| Linux kernel | Subsystem frameworks | Integrate with frameworks such as IIO, input, GPIO, regmap, V4L2, and network drivers. |
| Linux kernel | Power management and clocks | Implement runtime PM, suspend/resume, and clock/regulator handling. |
| Linux kernel | Kernel debugging and tracing | Use printk, dynamic debug, ftrace, KGDB, and oops analysis. |
| Linux kernel | Kernel testing | Use KUnit, kselftest, and QEMU-based test setups. |
| Linux kernel | Kernel contribution workflow | Prepare patches, run checkpatch, and follow the submission process. |
| Linux kernel | Rust-for-Linux interoperability | Understand where Rust drivers coexist with C subsystems and how C interfaces are bound. |
| Delivery and operations | CI/CD | Automate builds, tests, analysis, and releases for C projects. |
| Delivery and operations | Logging and diagnostics | Implement lightweight logging, assertions, and diagnostic output. |
| Delivery and operations | Documentation | Document code and APIs with Doxygen and maintain developer guides. |
| Delivery and operations | Release and versioning | Manage semantic versioning, ABI compatibility, and reproducible builds. |
| Delivery and operations | Legacy code and C++ interoperability | Maintain legacy C, refactor safely, and interoperate with C++ via extern "C". |

Total skills: 76 across 9 classifications.
