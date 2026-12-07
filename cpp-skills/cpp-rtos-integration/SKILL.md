---
name: cpp-rtos-integration
description: Use when integrating C++ objects with FreeRTOS, Zephyr, or another RTOS. Covers task design and object lifetimes, queues and synchronization primitives, C++-safe ISR patterns, static allocation and memory partitioning, C++ runtime feature policy under the RTOS. Not for bare-metal scheduling (see cpp-real-time-execution), interrupt and DMA mechanics (see cpp-interrupts-and-dma), startup and linker layout (see cpp-embedded-project-setup).
---

# RTOS Integration in C++

## Scope
In: C++ task wrappers over FreeRTOS or Zephyr, object lifetime rules for task-owned and task-shared objects, typed queue and synchronization wrappers, ISR-context call discipline, static allocation and memory partitioning of RTOS kernel objects, and the C++ runtime feature policy the firmware build compiles under.
Out (see other skills): interrupt entry/exit and DMA buffer mechanics → cpp-interrupts-and-dma; startup code, vectors, linker scripts → cpp-embedded-project-setup; worst-case timing analysis and priority arithmetic → cpp-real-time-execution; footprint levers outside the RTOS → cpp-resource-constrained-programming; register and HAL wrappers → cpp-hardware-abstraction; host threads and std::mutex code → cpp-concurrency-and-coroutines; failure taxonomy once exceptions are off → cpp-error-handling.

## Workflow
1. **Fix the runtime feature policy before writing task code**: decide exceptions, RTTI, and dynamic allocation as one project-wide switch; every later step inherits it. Record the exact flags in the build file; mixing policies across translation units is an ODR violation, not a style choice.
2. **Choose kernel-object creation mode**: with `configSUPPORT_DYNAMIC_ALLOCATION=0` (FreeRTOS) or `CONFIG_DYNAMIC_THREAD=n` (Zephyr), every task, queue, mutex, and timer comes from storage you declare; otherwise name the heap (`pvPortMalloc` pool or Zephyr system heap) and who frees each object. Prefer static mode on new projects.
3. **Wrap each task as a class**: one class per task, a static trampoline as the C entry point, a non-static `run()` member as the body. The task object gets static storage or a dedicated pool — never a stack frame that dies before the scheduler starts the task.
4. **Bind object lifetimes to the scheduler**: objects shared between tasks must outlive every consumer; a task may destroy its own wrapper but never another task's objects. Use an explicit `init()` phase instead of relying on static-constructor order across translation units.
5. **Wrap each kernel primitive once**: one thin typed wrapper per primitive (queue, mutex, semaphore, timer); application code includes only the wrapper, so a FreeRTOS-to-Zephyr port touches one file per primitive.
6. **Classify every call site as ISR or thread context** and enforce it in the API: `FromISR` forms only from ISRs, blocking calls only from threads; name the functions so the wrong call does not compile.
7. **Verify**: build all sources under the recorded policy, start the scheduler with every kernel object statically allocated, and show heap usage (`xPortGetFreeHeapSize`, Zephyr kernel statistics) is flat after startup in static mode.

## Task wrapper and lifetime rules
```cpp
class SensorTask {
public:
    void init();                                  // create queue handles, open drivers
    void start() {                                // call after init, before scheduler start
        handle_ = xTaskCreateStatic(&trampoline, "sensor", kStackWords,
                                    this, kPriority, stack_.data(), &tcb_);
    }
private:
    static void trampoline(void* arg) {           // C boundary: no unwinding crosses here
        static_cast<SensorTask*>(arg)->run();
        vTaskDelete(nullptr);                     // a FreeRTOS task entry never returns
    }
    void run();                                   // task body: loop on queues, no new/delete
    alignas(portBYTE_ALIGNMENT) StaticTask_t tcb_{};
    StackType_t stack_[kStackWords]{};
    TaskHandle_t handle_{};
};
SensorTask g_sensor;                              // static storage; g_sensor.init() in setup
```
- Zephyr equivalent: `K_THREAD_STACK_MEMBER` inside the class, `k_thread_create` (static mode) or `K_THREAD_DEFINE`; returning from a Zephyr thread entry exits the thread cleanly, the FreeRTOS rule above still applies.
- A task may `delete this` as its last statement (self-delete pattern); nothing else may destroy a task object while the scheduler can still wake it.
- Queue payloads: pass small PODs by value; pass large payloads as pointers into a pool with a documented give-back protocol → cpp-raii-and-ownership. Never enqueue a pointer to a stack object.

## Primitive mapping and wrapper rules
| Need | FreeRTOS | Zephyr | Wrapper rule |
|---|---|---|---|
| FIFO message passing | `xQueueSend` / `xQueueReceive` | `k_msgq` | template `Queue<T, N>` over static storage; timeout parameter is `std::chrono`, converted to ticks inside |
| Mutual exclusion | `xSemaphoreCreateMutex` (priority inheritance) | `k_mutex` (inherits) | never a binary semaphore as a lock — that is signalling, and it inverts unboundedly |
| Event signalling | `xSemaphoreGive` / `GiveFromISR` | `k_sem_give` | ISR-visible give only through the ISR-tagged wrapper |
| Periodic wake | `xTimerCreate` (runs in daemon task) | `k_timer` (runs in ISR context) | Zephyr timer callbacks are ISR context: no blocking C++ inside → cpp-interrupts-and-dma |
| Task notification | `xTaskNotifyWait` | direct `k_thread_notify` | use for single-waiter wakeup; a queue when two tasks wait on the same event |

## C++ runtime feature policy under the RTOS
| Feature | Default policy | Consequence and enforcement |
|---|---|---|
| Exceptions | off (`-fno-exceptions`) unless the vendor toolchain certifies unwinding | task bodies propagate failures as error codes → cpp-error-handling; nothing may throw across the trampoline |
| RTTI | off (`-fno-rtti`) | no `dynamic_cast`/`typeid`; use tag enums or CRTP → cpp-object-oriented-design |
| `operator new`/`delete` | disabled with static kernel-object mode | allocating standard containers are latent aborts → cpp-resource-constrained-programming |
| Static constructors | run, but must not call RTOS APIs | the scheduler is not started during `__libc_init_array`; kernel objects appear in the explicit `init()` phase |
| `std::thread`, `std::mutex` | unavailable on bare-metal standard libraries | use the RTOS wrappers from the mapping table, never a host threading shim |

## Rules
- Never call a blocking RTOS API from an ISR or from a Zephyr `k_timer` handler; only `FromISR` forms are legal there.
- Never let a FreeRTOS task entry function return; the trampoline ends in `vTaskDelete(nullptr)`.
- Never allocate a task's stack or TCB from the creating caller's stack; static buffers or a dedicated pool only.
- Never compile some translation units with exceptions and others without; the flag set is one project-wide decision.
- Never create kernel objects from C++ static constructors; the order is unspecified and the scheduler is not running.
- Never pass a pointer to a stack object through a queue or share a stack object across tasks.
- Prefer one wrapper file per kernel primitive; application code never includes `FreeRTOS.h` or Zephyr headers directly.

## Done when
- The build compiles RTOS and application sources under one recorded feature policy, and the flags appear in the build file.
- In static mode every task, queue, mutex, and timer is created through a `...Static` API or Zephyr object definition, and the heap watermark is flat after startup.
- Every task is one class with a static trampoline; a grep for task entry points shows none that can return.
- No application file outside the wrapper layer includes an RTOS header (grep-verifiable).
- Every ISR-visible function calls only `FromISR` APIs (grep-verifiable against the wrapper names).
