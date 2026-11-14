---
name: python-desktop-applications
description: Use when building graphical desktop interfaces. Covers Qt/Tk/wx structure, separating UI from application logic, event loops, per-OS packaging. Not for web UIs (see python-web-applications), CLI tools (see python-command-line-applications).
---

# Python Desktop Applications

## Scope
In: GUI framework choice (PySide/PyQt, Tk, wx), UI/logic layering, event-loop discipline, worker threading, per-OS packaging of the app.
Out (see other skills): web UIs → python-web-applications; CLI tools → python-command-line-applications; library packaging mechanics → python-packaging-and-distribution; asyncio internals → python-async-programming.

## Workflow
1. **Pick one framework.** PySide6/PyQt for real applications (widgets, layouts, signals, maturity); Tkinter for tiny built-in tools (zero deps, CustomTkinter for theming); wx when a native look is a hard requirement.
2. **Layer strictly: UI → application → domain.** Widgets live only in the UI layer; the application layer is plain Python with **no GUI imports**; it exposes callables and emits callbacks/signals. This is what makes logic testable headless.
3. **Never block the event loop.** Anything over ~50 ms (file I/O, network, compute) runs in a worker (`QThreadPool` + signals, or thread + queue drained by Tk's `after`). Progress arrives via signals; cancellation is a cooperative flag checked by the worker.
4. **Signals discipline:** payloads are primitives or immutable objects; slots stay small; no signal chains deeper than two hops — introduce a controller instead. Disconnect or parent properly so callbacks don't leak (see python-resource-management).
5. **State and settings:** app settings via QSettings or a TOML file (see python-configuration-management); persist window geometry; user data goes under `platformdirs` paths — never inside the app bundle.
6. **One event loop.** A single `app.exec()`; no nested loops (modal dialogs are the sanctioned exception); the quit-on-last-window policy is stated explicitly.
7. **Package per OS:** PyInstaller specs (or Briefcase) built **on each target OS in CI** — cross-packaging is suffering. Resources come from `importlib.resources` or spec `datas`, never `__file__`-relative paths that break when frozen. macOS signing/notarization steps are documented (mechanics in python-packaging-and-distribution).
8. **Verify**: application-layer tests run headless with pytest; CI smoke-launches the UI with `QT_QPA_PLATFORM=offscreen`; widget flows follow a manual checklist per release.

## Layering + worker pattern
```python
class ExportWorker(QRunnable):                      # UI layer owns the worker shell
    finished = Signal(object)                      # payload: immutable result
    def run(self):  # runs off the GUI thread
        result = export_app.use_case(...)          # application layer — no Qt imports
        self.finished.emit(result)

class ExportPanel(QWidget):
    def on_go(self):                               # slot: start work, never do it
        self.btn.setEnabled(False)
        QThreadPool.globalInstance().start(ExportWorker(self))
```

## Platform paths
```python
data = PlatformDirs("MyApp", "Acme").user_data_path   # %APPDATA% / ~/Library / ~/.local/share
```

Application-layer tests need no display: `pytest tests/test_export_app.py` runs without Qt loaded at all — that import failing is the layering test.

## Packaging matrix
| Target | Build on | Artifact |
|---|---|---|
| Windows | windows runner | installer, signed |
| macOS | macos runner | .app in .dmg, notarized |
| Linux | linux runner | AppImage / deb |

## Rules
- No GUI imports below the UI layer; the application layer imports nothing from Qt/Tk/wx.
- No long-running work in slots or callbacks — worker threads only, with progress and cancel.
- No nested event loops.
- No `__file__`-relative resource paths; use `importlib.resources` or packaged datas.
- Per-OS artifacts are built on that OS in CI, with signing steps documented.

## Done when
- The application layer imports and tests headless (no display needed).
- Every long operation runs in a worker with progress and cooperative cancellation.
- Settings and window geometry persist across restarts; user data lives under platformdirs paths.
- Offscreen smoke test passes in CI; per-OS packaging specs produce installable artifacts.
