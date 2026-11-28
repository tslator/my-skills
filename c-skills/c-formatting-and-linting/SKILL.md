---
name: c-formatting-and-linting
description: Use when enforcing style mechanically. Covers clang-format configuration and style exceptions, include ordering, whitespace and brace policy, pre-commit integration, formatting-only commits and blame strategies, lint rules beyond formatting. Not for semantic defect analysis (see c-static-analysis), project-wide standard adoption programs (see c-coding-standards).
---

# Formatting and Linting

## Scope
In: style enforced by tools instead of by argument — `.clang-format` authoring, include order
as a formatter concern, whitespace/brace/newline lint rules, pre-commit and CI wiring, and
formatting-only commits with blame protection.
Out: semantic defect analysis and analyzer rules → c-static-analysis, mandated rule sets
(MISRA/CERT) and waivers → c-coding-standards, review process → c-code-review, header
contents → c-code-organization, language-level style conventions → c-language-practices.

## Workflow
1. **Settle style in the config, not in review**: if a style argument maps to a
   `.clang-format` key, add the key; unenforced prose keeps generating the same argument.
2. **Pick a base style** matching the code: `BasedOnStyle: LLVM` for new code, `Google` for
   Chromium-derived projects, `WebKit` for loose wrapping, `Linux` for kernel-style braces.
   Kernel code is its own case: it reformats with its own script and `--style=kernel`.
3. **Commit `.clang-format` at the repo root** so every editor, script, and CI job reads the
   same file (`--style=file` is the default once it exists); a style string passed on the
   command line is a divergence bug.
4. **Override only contested keys** on top of the base — the config block below lists the
   usual suspects; never re-declare a whole preset by hand.
5. **Encode include order** with `IncludeBlocks: Regroup` plus `IncludeCategories`; what a
   header contains belongs to c-code-organization, the sort order is yours.
6. **Do the one-time tree reformat as one isolated commit** recorded in
   `.git-blame-ignore-revs` (see Blame protection); never mix it with behavior changes.
7. **Wire enforcement twice**: a local pre-commit hook or `make format` for convenience, and
   a CI check job as the real gate — hooks are skippable with `--no-verify`, CI is not.
8. **Verify**: `clang-format --dry-run -Werror $(git ls-files '*.c' '*.h')` exits 0, and a
   deliberately misindented line makes it exit nonzero.

## .clang-format
```yaml
# Repo root, committed. Start from a preset, override only contested keys.
BasedOnStyle: LLVM
Language: Cpp
ColumnLimit: 100            # top argument source; pick 80/100/120 once
IndentWidth: 4
UseTab: Never               # ForIndentation for kernel-style tab indent
PointerAlignment: Left      # int *p
DerivePointerAlignment: false
AllowShortIfStatementsOnASingleLine: false
AllowShortLoopsOnASingleLine: false
BreakBeforeBraces: Custom
BraceWrappers:
  AfterFunction: true
  AfterControlStatement: Never
AlignConsecutiveAssignments: Consecutive
SortIncludes: CaseSensitive
IncludeBlocks: Regroup
IncludeCategories:          # own header first, then project, then system
  - Regex: '^"[a-z0-9_/]*\.h"$'
    Priority: 1
  - Regex: '^<project/'
    Priority: 2
  - Regex: '^<.*>$'
    Priority: 3
```
`--style=file` walks up from each source file to find this file, so one copy at the root
covers the tree; `--style=file:.clang-format-extra` merges overrides without editing it.

## Verification and enforcement commands
| Purpose | Command |
|---|---|
| Check all tracked sources (CI gate) | `clang-format --dry-run -Werror $(git ls-files '*.c' '*.h')` |
| Check/format only staged changes | `git clang-format --staged --diff` (drop `--diff` to apply) |
| Fix in place | `clang-format -i $(git ls-files '*.c' '*.h')` |
| Prove the config parses | `clang-format --dump-config --style=file >/dev/null` |
| Complexity lint (boundary into c-static-analysis) | `lizard --CC 10 src/` or `pmccabe` |

Pin the clang-format version in CI (`apt-get install clang-format-17`): different LLVM
releases reformat differently, so an unpinned formatter produces churn; developers must use
the same version, via the pre-commit hook or a project-pinned binary path.

## Blame protection
```bash
git ls-files '*.c' '*.h' | xargs clang-format-17 -i
git commit -am "style: reformat with clang-format-17, no functional changes"
git rev-parse HEAD >> .git-blame-ignore-revs
git config blame.ignoreRevsFile .git-blame-ignore-revs   # per clone
```
Reviewers get correct history with `git log --ignore-revs-file .git-blame-ignore-revs`;
GitHub takes the same file under Settings → General → Diff settings. Day-to-day, use
`git clang-format` so only your changed lines are touched.

## Lint beyond formatting
- Trailing whitespace and tabs: `grep -rnP '[ \t]+$|\t' --include='*.[ch]' .` fails the
  build; also set `git config core.whitespace` and run `git diff --check`.
- Final newline: every text file ends with `\n`; check `test "$(tail -c1 f)" = ""`.
- Max line length as a hard error: the formatter will not wrap comments or string literals,
  so enforce separately: `awk 'length > 100 { print FILENAME":"FNR; exit 1 }'`.
- Generated code: clang-format has no ignore file, so exclude generated paths in the check
  script (`grep -v '^src/gen/'`) and never hand-edit them.
- Complexity: `lizard`/`pmccabe` catch what formatting cannot; check selection and triage
  belong to c-static-analysis.

## Rules
- Never commit a style opinion that is not expressed in `.clang-format`; if review comments
  repeat, add the key instead.
- Never mix a reformat with behavior changes in one commit; reviewers cannot separate them.
- Never run `clang-format -i` over files you did not touch outside a dedicated reformat
  commit — drive-by reformatting destroys blame.
- Never let the formatter version float in CI; pin it and record the pinned version next to
  the CI job.
- Prefer `git clang-format` (changed lines only) over whole-tree `-i` for day-to-day work.

## Done when
- `.clang-format` is committed at the repo root and
  `clang-format --dry-run -Werror $(git ls-files '*.c' '*.h')` exits 0.
- CI runs that check with a pinned clang-format version and fails on any diff; the local
  hook is convenience, the CI job is the gate.
- Any historical reformat lives in its own commit listed in `.git-blame-ignore-revs`.
- A file with trailing whitespace, a missing final newline, or an over-length line fails
  the lint step.
