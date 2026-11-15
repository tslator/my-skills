#!/usr/bin/env python3
"""Create or reset the sandbox/ test harness used to exercise the installer.

The sandbox fakes two environments so installer tests never touch the real
$HOME or this repo's .opencode/ directory:

- `sandbox/home/.config/opencode/skills/` - fake global install target
  (stands in for a real user's home directory);
- `sandbox/proj/` - fake consumer project with `opencode.json` and a
  `.opencode/skills/` directory.

Running this script is idempotent: it creates whatever is missing and never
deletes anything outside `sandbox/`. Pass `--reset` to wipe `sandbox/`
first and rebuild from scratch.
"""

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SANDBOX = ROOT / "sandbox"

README = """# Sandbox

Throwaway tree used to test `scripts/install_skills.py`. **Installer tests
must only ever run against this sandbox - never against the real $HOME or
this repo's `.opencode/` directory.**

## Layout

- `home/.config/opencode/skills/` - fake global install target (pass
  `--home sandbox/home` or set `XDG_CONFIG_HOME` to `sandbox/home/.config`).
- `proj/` - fake consumer project (`opencode.json` + `.opencode/skills/`);
  pass `--project sandbox/proj`.

## Reset

```bash
python3 scripts/make_sandbox.py           # create anything missing
python3 scripts/make_sandbox.py --reset   # wipe sandbox/ and rebuild
```

## Live E2E

`scripts/e2e_http_catalog.py` runs the sandbox against a real `opencode
serve` instance (V2 HTTP API): stage 1 serves `dist/catalog` on localhost
and proves skills are advertised, load via the `skill` tool, and the cache
refreshes only on version bumps; stage 2 proves `enable`/`disable`
zero-copy discovery from the checkout; stage 3 proves `gate` makes draft
skills require approval while ready skills do not.

```bash
python3 scripts/e2e_http_catalog.py            # all stages
python3 scripts/e2e_http_catalog.py --stage 1  # one stage
```

Requires `opencode` v2 on PATH with a working provider; LLM steps use a
small model (`--model provider/model` to change). The harness resets this
sandbox itself, starts and stops its own servers, and never touches the
real $HOME.
"""

PROJECT_CONFIG = '{\n  "$schema": "https://opencode.ai/config.json"\n}\n'


def ensure_dir(path: Path) -> None:
    action = "exists" if path.is_dir() else "created"
    path.mkdir(parents=True, exist_ok=True)
    print(f"  {action}: {path.relative_to(ROOT)}")


def ensure_file(path: Path, content: str) -> None:
    action = "exists" if path.is_file() else "created"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_text(content)
    print(f"  {action}: {path.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--reset",
        action="store_true",
        help="delete sandbox/ entirely before recreating it",
    )
    args = parser.parse_args()

    if args.reset and SANDBOX.exists():
        target = SANDBOX.resolve()
        if target.parent != ROOT:
            print(f"REFUSING to reset {target}: not the repo sandbox/", file=sys.stderr)
            return 1
        shutil.rmtree(target)
        print(f"reset: removed {SANDBOX.relative_to(ROOT)}")

    print(f"building sandbox under {SANDBOX.relative_to(ROOT)}/")
    ensure_dir(SANDBOX / "home" / ".config" / "opencode" / "skills")
    ensure_dir(SANDBOX / "proj" / ".opencode" / "skills")
    ensure_file(SANDBOX / "proj" / "opencode.json", PROJECT_CONFIG)
    ensure_file(SANDBOX / "README.md", README)
    print("OK: sandbox ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
