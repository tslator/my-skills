---
name: python-command-line-applications
description: Use when building command-line interfaces. Covers argparse/typer/click, argument design, help text, exit codes, stdin/stdout conventions, shell completion. Not for OS automation and subprocess use (see python-system-automation), long-running workers (see python-background-jobs).
---

# Python Command-Line Applications

## Scope
In: CLI framework choice, argument/flag design, help text, exit-code conventions, stdin/stdout/stderr discipline, shell completion.
Out (see other skills): subprocess and OS automation → python-system-automation; daemons and workers → python-background-jobs; exception taxonomy → python-error-handling; config layering → python-configuration-management.

## Workflow
1. **Pick a framework:** Typer for new tools (type-hint driven, completion built in), Click where its plugin ecosystem helps, argparse when zero dependencies are required. One framework per tool.
2. **Structure:** `main(args) -> int` returns an exit code; the entry point is `sys.exit(main())`. Command callbacks are thin wrappers over importable library functions — the CLI is a UI, and the logic must be testable without spawning a process.
3. **Design arguments as a contract:** subcommands per noun/verb (`app orders export`); `--options` for everything except obvious positional args; short+long forms (`-o/--output`); declare types and `choices` so bad input fails at parse time; every subcommand's help has a one-line summary and at least one example in the epilog.
4. **Streams are the contract:** data → stdout, human logs and diagnostics → stderr, errors → stderr with non-zero exit. `--json` opts into machine-readable stdout; `-` means stdin/stdout; detect `sys.stdout.isatty()` and drop colors/spinners automatically when piped.
5. **Exit codes:** 0 success, 1 generic failure, 2 usage error (framework convention); reserve a short list of domain codes (3 = not found, 4 = auth) and document them in `--help`.
6. **Interactive behavior is TTY-gated:** prompt only when attached to a terminal; provide `--yes`/`--no-input` for automation; respect `NO_COLOR`. Non-interactive mode never blocks on a prompt — it fails with a clear message instead.
7. **Ship completion from day one** — Typer/Click generate it (`--install-completion` or the documented `eval` line); note it in the README.
8. **Verify**: command functions tested directly with pytest; `CliRunner`/subprocess smoke tests prove exit codes and stream separation; a `--help` snapshot test keeps help text honest.

## Skeleton
```python
app = typer.Typer(help="Order tooling.\n\nExit codes: 0 ok · 1 error · 2 usage · 3 not found")

@app.command()
def export(output: Path = Path("-"), as_json: bool = False) -> int:
    """Export orders. Reads nothing; writes CSV (or JSON) to stdout by default."""
    return do_export(output, as_json)         # logic lives in an importable function

def main() -> int: return app()               # console_script: app = pkg.cli:main
```

## Stream & TTY conventions
| Situation | Behavior |
|---|---|
| stdout piped (`not isatty`) | no colors, no spinners, data only |
| `--json` | stdout is exactly one JSON document |
| prompt needed, no TTY | fail with "use --yes" style message |
| secrets | env var or stdin — never argv (`ps` sees it; see python-application-security) |

## Testing without a shell
```python
from typer.testing import CliRunner

def test_export_json_to_stdout():
    result = CliRunner().invoke(app, ["export", "--json"])
    assert result.exit_code == 0
    json.loads(result.stdout)                    # stdout is pure data
    assert "\x1b[" not in result.stdout          # no color codes when piped
```

## Rules
- No business logic inside command callbacks — importable functions only.
- stdout carries data only; all diagnostics go to stderr.
- Every command documents its exit codes in help text.
- No prompts, colors, or spinners when not a TTY unless explicitly forced.
- No secrets in argv.

## Done when
- Every command's logic is unit-testable without subprocesses.
- Tests prove stream separation and exit codes for success and failure paths.
- `--help` shows summary, example, and exit-code table for every subcommand.
- Completion installed/documented; automation flags (`--yes`/`--no-input`) exist and are tested.
