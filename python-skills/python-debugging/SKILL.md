---
name: python-debugging
description: Use when diagnosing failures and unexpected behavior. Covers traceback reading, pdb/breakpoint, post-mortem inspection, bisection, minimal reproducible cases. Not for production observability (see python-logging-and-observability), performance profiling (see python-performance-optimization).
---

# Python Debugging

## Scope
In: traceback reading, pdb/breakpoint workflows, post-mortem inspection, git bisect, minimal repro construction.
Out (see other skills): production observability and log design → python-logging-and-observability; performance profiling → python-performance-optimization; exception taxonomy design → python-error-handling.

## Workflow
1. **Reproduce before you fix.** No reliable repro, no fix — capture the exact command, inputs, and environment first. If it is intermittent, record seeds, timing, and concurrency so it becomes reproducible.
2. **Read the traceback bottom-up.** The last frame is where it *blew up*, not where it *broke*. Find the first frame in your code, check exception chaining ("The above exception was the direct cause…"), then inspect the locals that frame assumed.
3. **Prefer post-mortem over print spam.** Inspect real state at failure:
   ```bash
   PYTHON_POSTMORTEM=1 python app.py          # 3.13+: drops into pdb on uncaught error
   ```
   or `import pdb; pdb.post_mortem()` in the except block; under pytest use `--pdb`.
4. **Debug interactively at the suspect site:** drop `breakpoint()` in, walk state with `p`/`pp`, move frames with `up`/`down`; use conditional breakpoints (`break 42, len(batch) > 1`) when the loop only fails on one iteration.
5. **If a change caused it, bisect mechanically:** `git bisect start && git bisect bad && git bisect good <tag> && git bisect run pytest tests/test_x.py::test_y` — never by eye.
6. **Shrink complex repros to minimal ones:** remove inputs and code until it stops failing, then add back one line at a time. The minimal repro usually *is* the fix insight.
7. **Verify**: a regression test that fails on the broken code and passes after the fix — write it before touching the fix.

## pdb quick reference
| Command | Meaning |
|---|---|
| `n` / `s` | next line / step into |
| `c` / `l` | continue / list source |
| `p expr` / `pp expr` | print / pretty-print |
| `up` / `down` | move between frames |
| `break file:line, cond` | conditional breakpoint |
| `interact` | drop to a full REPL with live locals |

## pytest debugging aids
```bash
pytest --lf -x            # rerun only last-failed, stop at first error
pytest -k expiry -s       # one test, no output capture
pytest --pdb              # drop to pdb at the failure site
pytest -p no:cacheprovider --randomly-seed=1234   # replay a flaky order
```
Intermittent failures are usually shared state, time, or randomness — pin the seed and the clock before assuming a heisenbug.

## Traceback anatomy — read in this order
1. Last line: exception class and message (the *what*).
2. Last frame in **your** code (the *where* — start pdb here).
3. Chained exceptions above ("direct cause" / "during handling") — the real origin is often the first block.
4. Argument values shown in 3.11+ tracebacks (`e.g. len(batch) == 0`).

## Failure modes
| Symptom | Likely cause | Check |
|---|---|---|
| Bug vanishes when you add a print or breakpoint | timing or ordering dependence | pin the seed, record the interleaving, use logging with timestamps instead |
| Fix passes locally, fails in CI | environment or shared state | diff interpreter, env vars, timezone, test order |
| Bisect verdict flips between runs | flaky test used as bisect oracle | repeat the test N times first; bisect only on a deterministic verdict |
| Patched the frame that raised, bug returns | symptom fixed, origin missed | walk up to the first frame that received the bad value |

## Decision rule: when bisect beats reading
Bisect when a previously passing state is known and the change set is large. Read the code when the failing frame is in a short, recent diff. Bisecting a flaky test without first stabilizing the oracle produces a confident wrong commit.

## Rules
- No fix without a regression test that demonstrably failed before it.
- No speculative fixes: change code only after observing the failing state (pdb, post-mortem, or bisect result).
- Debug prints, `breakpoint()` calls, and temporary logging are removed before commit (grep the diff).
- Bisect runs are scripted with a pass/fail command; record the culprit commit in the fix description.

## Done when
- A regression test exists, failed on the pre-fix commit, and passes after.
- The root cause is stated in one sentence in the change description.
- The diff contains no `breakpoint()`, debug prints, or scratch logging.
- If bisected: culprit commit recorded; if minimized: the minimal repro is in the test.
