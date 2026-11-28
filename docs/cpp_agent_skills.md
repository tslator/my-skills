# C++ Programming Agent Skills Collection

Each row defines one focused skill. Orchestration skills compose atomic skills without duplicating their guidance. Select only the skills relevant to the project and verify tool/API compatibility against its target versions.

| Classification | Skill | Brief description |
|---|---|---|
| Project foundation | Project setup | Establish directory layout, C++ standard, compiler, and development environment. |
| Project foundation | Dependency management | Select, pin, and integrate libraries using Conan, vcpkg, or project-approved alternatives. |
| Project foundation | Configuration management | Separate compile-time options, generated configuration, and runtime settings. |
| Project foundation | Toolchain management | Select compatible compilers, standard libraries, SDKs, and target architectures. |
| Project foundation | Development environment | Configure editor tooling, clangd, compilation databases, and reproducible development environments. |
| Language and resource management | Modern C++ practices | Apply language features appropriate to the selected standard and supported toolchains. |
| Language and resource management | Value semantics and initialization | Manage copying, moving, initialization, conversions, and object invariants. |
| Language and resource management | RAII and ownership | Use deterministic cleanup, smart pointers, and explicit ownership and lifetime contracts. |
| Language and resource management | Memory and allocation | Manage alignment, allocators, memory resources, pools, and allocation constraints. |
| Language and resource management | Templates and concepts | Implement constrained generic code, type traits, and understandable template diagnostics. |
| Language and resource management | Compile-time programming | Use constant evaluation and compile-time computation to simplify runtime behavior. |
| Language and resource management | Standard library containers and algorithms | Select containers, iterators, algorithms, and ranges with correct invalidation and lifetime handling. |
| Language and resource management | Error handling | Choose exceptions, error codes, or result types and define exception-safety guarantees. |
| Language and resource management | Concurrency and coroutines | Use threads, synchronization, atomics, and coroutine lifetimes safely; select execution models deliberately. |
| Architecture and design | Code organization | Structure namespaces, headers, translation units, and supported module interfaces. |
| Architecture and design | API and library design | Design interfaces with clear contracts, ownership, compatibility, and dependency boundaries. |
| Architecture and design | Object-oriented design | Apply encapsulation, composition, inheritance, and runtime polymorphism appropriately. |
| Architecture and design | Design patterns | Apply suitable patterns such as strategy, factory, observer, type erasure, and dependency injection. |
| Architecture and design | Data-oriented design | Organize data layouts and processing around locality, throughput, and measurable workload needs. |
| Build tools | CMake | Define target-based builds, presets, toolchain files, dependencies, and install/export rules. |
| Build tools | Meson and Ninja | Configure Meson projects and use Ninja as a build executor. |
| Build tools | Make and legacy builds | Maintain Makefiles and integrate existing or vendor-specific build systems. |
| Build tools | Compiler and linker configuration | Set warnings, optimization, sanitizers, visibility, link-time optimization, and linker options. |
| Build tools | Cross-compilation | Configure sysroots, host tools, target libraries, and architecture-specific toolchains. |
| Build tools | Libraries and package distribution | Build static/shared libraries and distribute consumable packages with dependency metadata. |
| Build tools | ABI and binary compatibility | Manage symbol visibility, runtime-library compatibility, interface evolution, and binary boundaries. |
| Testing | Unit testing | Design isolated tests for functions, classes, templates, and boundary conditions. |
| Testing | Test frameworks | Configure GoogleTest, Catch2, doctest, or an existing framework and integrate test discovery. |
| Testing | Mocking and test doubles | Use fakes, stubs, GoogleMock, or interface seams to substitute dependencies. |
| Testing | Integration and system testing | Verify component interactions, external services, end-to-end behavior, and failure recovery. |
| Testing | Property-based and fuzz testing | Exercise invariants and malformed inputs using tools such as RapidCheck, libFuzzer, or AFL++. |
| Testing | Coverage and regression testing | Measure line/branch coverage and maintain reproducible regression suites. |
| Testing | Sanitizers and dynamic analysis | Detect memory errors, undefined behavior, and races using compatible sanitizers and Valgrind. |
| Testing | Benchmarking and performance tests | Measure latency, throughput, allocation, and resource regressions using representative workloads. |
| Embedded and real-time | Embedded project setup | Establish startup integration, linker layout, board configuration, and embedded toolchain settings. |
| Embedded and real-time | Hardware abstraction and peripheral access | Wrap registers and vendor HALs with controlled overhead and explicit hardware access semantics. |
| Embedded and real-time | Interrupts and DMA | Handle interrupt context, buffer lifetimes, cache coherency, and DMA ownership transitions. |
| Embedded and real-time | RTOS integration | Integrate C++ objects, tasks, queues, and synchronization with FreeRTOS, Zephyr, or the target RTOS. |
| Embedded and real-time | Resource-constrained C++ | Control allocation, stack usage, runtime features, exceptions, RTTI, and binary size according to target constraints. |
| Embedded and real-time | Real-time execution | Bound execution paths, avoid unbounded blocking, and analyze scheduling and priority inversion. |
| Embedded and real-time | Firmware lifecycle and power management | Implement initialization, shutdown, low-power transitions, and update/recovery integration. |
| Embedded and real-time | Embedded verification | Combine host tests, target tests, simulation, hardware-in-the-loop, and timing measurements. |
| Linux systems | POSIX resource wrappers | Wrap descriptors, mappings, processes, and other OS resources with explicit RAII semantics. |
| Linux systems | Processes, signals, and IPC | Implement process control and IPC while respecting signal-safety and process-boundary constraints. |
| Linux systems | Networking and asynchronous I/O | Build network clients/servers and event-driven I/O using sockets, epoll, or suitable libraries. |
| Linux systems | Linux services and diagnostics | Integrate services with systemd, logging, crash reporting, and operational diagnostics. |
| Linux systems | Userspace hardware access | Access device interfaces through documented ioctl contracts, sysfs, GPIO, buses, or UIO. |
| Linux systems | Embedded Linux integration | Integrate C++ applications, libraries, and SDKs into Yocto or Buildroot workflows. |
| Linux systems | Kernel interface boundaries | Keep upstream Linux kernel drivers in supported kernel languages; use C++ for userspace clients and test tooling, not in-kernel C++ modules. |
| Application domains and interoperability | C and foreign-function interfaces | Expose C-compatible interfaces and integrate other languages without leaking exceptions or ambiguous ownership. |
| Application domains and interoperability | Desktop and GUI applications | Build event-driven desktop applications with frameworks such as Qt, including UI-thread constraints. |
| Application domains and interoperability | Database access and persistence | Use database libraries, prepared statements, transactions, and safe connection lifecycles. |
| Application domains and interoperability | Serialization and protocol handling | Encode, decode, validate, and version structured data and binary protocols. |
| Application domains and interoperability | Scientific and numerical computing | Integrate numerical libraries and manage precision, vectorization, and reproducible computations. |
| Quality, security, and maintenance | Formatting and static analysis | Configure clang-format, clang-tidy, compiler diagnostics, and focused analysis gates. |
| Quality, security, and maintenance | Secure coding and undefined behavior | Prevent lifetime, bounds, arithmetic, input-validation, and concurrency vulnerabilities. |
| Quality, security, and maintenance | Coding standards and safety | Apply selected C++ guidelines or safety standards with documented deviations and supporting evidence. |
| Quality, security, and maintenance | Debugging and profiling | Use GDB/LLDB, core dumps, perf, and allocation profiling to diagnose measured problems. |
| Quality, security, and maintenance | Legacy modernization | Refactor incrementally, preserving behavior while replacing unsafe constructs and obsolete idioms. |
| Delivery and operations | CI/CD | Automate compiler/platform matrices, builds, tests, analysis, packaging, and controlled releases. |
| Delivery and operations | Reproducible builds and supply chain | Control build inputs and dependency provenance; generate inventories and verify release artifacts. |
| Delivery and operations | Documentation | Maintain API reference, architecture notes, build instructions, and executable usage examples. |
| Delivery and operations | Release and deployment | Version and publish applications/libraries and manage installation, updates, and rollback procedures. |
| Orchestration | New general-purpose project | Coordinate setup, build tooling, dependencies, quality, testing, CI, and documentation through shared project decisions. |
| Orchestration | New embedded project | Coordinate target setup, hardware abstraction, RTOS/bare-metal constraints, verification, and firmware delivery. |
| Orchestration | New Linux application or service | Coordinate Linux interfaces, service integration, testing, packaging, CI, and deployment. |

**Total:** 66 skills across 11 classifications.
