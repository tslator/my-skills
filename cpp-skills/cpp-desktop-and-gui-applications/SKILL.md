---
name: cpp-desktop-and-gui-applications
description: Use when building event-driven desktop applications in C++ with frameworks such as Qt. Covers UI-thread constraints and marshalling, model and view architecture, signals and slots versus callbacks, resource and localization handling, per-OS packaging expectations, blocking hazards in the event loop. Not for general application structure (see cpp-code-organization), Linux service integration (see cpp-linux-services-and-diagnostics), serialization formats (see cpp-serialization-and-protocol-handling).
---

# Desktop And GUI Applications

## Scope
In: event-loop architecture for desktop apps, UI-thread affinity and marshalling rules, model/view design, signal-and-slot wiring, embedded resources and translation catalogs, per-OS packaging hazards, detecting work that blocks the event loop.
Out (see other skills): module and package boundaries → cpp-code-organization; daemon and systemd integration → cpp-linux-services-and-diagnostics; file and wire formats → cpp-serialization-and-protocol-handling; worker-thread and coroutine mechanics → cpp-concurrency-and-coroutines; build-system syntax → cpp-cmake; installer and artifact shipping → cpp-release-and-deployment; secret storage → out of scope for this area.

## Workflow
1. **Fix the threading model first**: exactly one GUI thread owns every widget. Any result produced off-thread must be marshalled back before touching the UI. If the app has no background work yet, state that rule in the code anyway; retrofitting affinity is far harder.
2. **Choose the data path**: every list, table, or tree gets a model class; views never hold data. Decide now whether the model is a plain in-memory model (rows < ~10k) or a lazy model that fetches on demand — the view code is identical either way.
3. **Wire with signals and slots, not raw callbacks**: use signals and slots across object boundaries; use a `std::function` callback only for single-owner, same-thread, short-lived notifications. Cross-thread connections must be explicit `Qt::QueuedConnection`, never `AutoConnection` when the boundary matters.
4. **Put all static assets in the resource system** (`.qrc` / `qt_add_resources`) and all user-visible strings in `tr()` from the first commit. Retrofitting either means touching every file.
5. **Define the packaging matrix early**: one row per target OS in the table below; each row's hazard is handled in CI, not at release time. Cross-compiling the Windows build from Linux → cpp-cross-compilation.
6. **Add a blocking detector**: a heartbeat timer that re-arms every 200 ms and logs when it fires late. Ship it behind a debug flag so hangs are reproducible from user reports.
7. **Verify**: run the app with `-platform offscreen` in CI; the heartbeat log must show zero late ticks while a scripted interaction exercises the slowest feature.

## UI-thread affinity and marshalling
| Situation | Correct pattern | Wrong pattern |
|---|---|---|
| Worker finishes, UI must update | `QMetaObject::invokeMethod(widget, [...]{ ... }, Qt::QueuedConnection)` | worker calls `setText` directly |
| Long computation at startup | `QtConcurrent::run` + future watcher, or a worker object moved to a `QThread` | `QThread::sleep` / sync network in a slot |
| Worker needs a value from the UI | emit a signal to the GUI thread, receive it back queued | shared mutable state with a mutex |
| Receiver may die before the event lands | connect with a `QPointer` guard or the 3-arg context-object connect | raw pointer in a lambda capture |
| Blocking third-party call | wrap in a worker object; never `QEventLoop::exec()` to "wait" | nested event loop re-entering slots |

Marshalling rule: queued connections copy captured values at emit time, so capture by value or by `QPointer`, never by reference to a stack object.

## Model/view architecture
- Implement `QAbstractListModel`/`QAbstractTableModel` subclasses; `data()` must be O(1) per cell and must never allocate or query.
- Wrap a model in `QSortFilterProxyModel` for filtering and sorting; never sort the source model in place, or selection and current-index tracking break.
- Structural changes must be bracketed: `beginInsertRows`/`endInsertRows` (or `beginResetModel` only for wholesale replacement; a reset destroys view state).
- For lazy models, `canFetchMore`/`fetchMore` page from the backing store; fetch in whole pages, emit one change signal per page.
- Expose custom roles as `roleNames()` entries; views and QML then bind by role instead of by integer.

## Signals and slots versus callbacks
| Boundary | Mechanism | Why |
|---|---|---|
| Object → object, any thread | signal/slot with explicit connection type | auto-disconnects on destroy, thread-safe |
| Object → its own private helper, same thread | direct call or `std::function` | no queue overhead, trivially testable |
| Library → application (third-party API) | adapter that converts the callback into a signal | keeps raw callbacks at one seam |
| Needs a return value now | plain method call | signals always return immediately |

Never connect the same signal-slot pair twice; guard with `Qt::UniqueConnection` or restructure. Always disconnect in the destructor when the connection outlives a member's logical lifetime.

## Resources, localization, packaging
- All icons, QML, shaders, and default config ship in `.qrc` (or CMake `qt_add_resources`) and are addressed as `:/...`; the working directory is not writable on macOS and Windows installs.
- Every user-visible string goes through `tr()` with the class as context; run `lupdate` → translate → `lrelease` in CI so a missing translation fails the build, not the user.
- Never concatenate translated fragments (`"Found " + n + " files"`); use `%1` placeholders so word order stays translatable.

| OS | Package form | Hazard to handle in CI |
|---|---|---|
| Windows | installer or portable dir | `windeployqt` must copy plugins; missing `platforms/qwindows.dll` = silent startup failure |
| macOS | `.app` bundle | `Info.plist` keys, code signing and notarization; resources must live inside the bundle |
| Linux | distro package or AppImage | `linuxdeploy` bundles the platform plugin; pick one Qt version per distro, never mix system Qt |

## Rules
- Never touch a widget, model consumed by a view, or `QPixmap` from a non-GUI thread; marshal with a queued connection instead.
- Never block the event loop: no sleep, synchronous network, or unbounded loop in a slot; move it to a worker and report progress by signal.
- Never use `AutoConnection` across a known thread boundary; state `Qt::QueuedConnection` explicitly.
- Never let a view own data; all list/table content lives in a model class.
- Never hardcode user-visible strings outside `tr()`, and never load assets from the working directory.
- Prefer one heartbeat watchdog over ad-hoc "is it frozen?" bug reports; late-tick logs name the blocking slot.
- Prefer `QPointer` or context-object connects for any connection whose receiver can die first.

## Done when
- A static check (grep or clang-tidy rule) shows no widget method called outside the GUI thread, and every cross-thread connect names its connection type explicitly.
- The app runs under `-platform offscreen` in CI and the watchdog log records zero late ticks during the scripted slow-feature exercise.
- Every list/table in the UI is backed by a model subclass; no view stores rows.
- All assets resolve through `:/` resource paths and a fresh build with translations removed still starts and shows English strings.
- Each OS in the packaging matrix has a CI artifact that launches from a clean machine without manual plugin copying.
