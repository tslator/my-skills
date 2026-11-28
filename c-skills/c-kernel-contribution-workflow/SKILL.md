---
name: c-kernel-contribution-workflow
description: Use when submitting C code to the kernel. Covers get_maintainer and mailing list selection, git send-email and patch series hygiene, checkpatch and kernel-lint gates, commit message conventions and tags, responding to review, Documentation requirements and ABI files. Not for general CI design (see c-ci-cd), module basics (see c-kernel-module-basics).
---

# Kernel Contribution Workflow

## Scope
In: maintainer/list selection, `git send-email` and series hygiene, pre-submit gates
(checkpatch, build, tests), commit-message conventions, review interaction, documentation
and ABI file requirements.
Out (see other skills): CI pipeline design → c-ci-cd, module mechanics →
c-kernel-module-basics, what to write in bindings YAML → c-kernel-platform-drivers,
kernel debugging during development → c-kernel-debugging-tracing.

## Workflow
1. **Identify the audience with the tools, not guesses**: `scripts/get_maintainer.pl`
   on the patch file gives maintainers, lists, and `linux-kernel` as the mandatory CC;
   check `MAINTAINERS` status — `Supported`/`Maintained` lists get the patch, `Orphan`
   entries go to the list.
2. **Build the series as a narrative**: one logical change per patch, buildable at every
   commit (bisectability), prepatches first (preparation), the fix last; cover letter for
   series ≥ 3 patches explaining why, not what.
3. **Run every gate before sending**: `checkpatch.pl --strict` on each patch, build with
   `W=1` for touched dirs, KUnit/kselftest for the subsystem → c-kernel-testing; paste
   nothing you have not run.
4. **Send with `git send-email --to=... --cc=...`** (never webmail, never attachments):
   plain-text inline patches, `[PATCH v2 3/7]` numbering from `format-patch`, thread
   replies to the list.
5. **Respond to review in-thread**: quote the concern, state the change, no "done";
   resend the full series as `v2` with a changelog after the `---`; add `Reviewed-by`/
   `Tested-by` tags reviewers gave. Silence > 2 weeks → polite ping on the same thread.
6. **Verify acceptance path**: after merge into `linux-next`/`tip`/subsystem tree, watch
   the 0day bot and `linux-next` allmodconfig builds for your files → c-ci-cd for your own
   pre-submit bot.

## Commit message anatomy
```
driver: foo: fix DMA completion race on teardown

The completion callback can run after foo_remove() has freed the ring,
because free_irq() was called after the buffer release. Reorder the
teardown so the IRQ is freed first, then cancel the work, then free
the ring.

BUG: unable to handle kernel NULL pointer dereference at ...
 foo_remove+0x42/0x80

Fixes: 0d12ab34cd56 ("driver: foo: add the driver")
Cc: stable@vger.kernel.org
Reported-by: Alice <alice@example.com>
Signed-off-by: Your Name <you@example.com>
```
- Imperative subject, prefix = subsystem path from `MAINTAINERS` style; body explains
  problem → approach → why this approach; every line ≤ 75 chars.
- `Fixes:` + `Cc: stable@` for anything a released kernel needs; `Reported-by`/`Co-developed-
  by`/`Acked-by` as earned. `Signed-off-by` asserts the DCO — never add someone else's.

## Pre-submit gates
```sh
scripts/checkpatch.pl --strict --no-tree -f foo.c        # whole-file, new code
git format-patch -1 && scripts/checkpatch.pl 0001-*.patch
make W=1 drivers/your/dir/ && make htmldocs             # docs build too
./tools/testing/kunit/kunit.py run --kunitconfig=lib/   # → c-kernel-testing
scripts/get_maintainer.pl 0001-*.patch                  # final recipient list
```
- `get_maintainer.pl` output goes verbatim into your send-email recipients; dropping
  `linux-kernel` or a listed maintainer gets the patch ignored or bounced.
- Kernel-lint extras: `make C=1` (sparse) and `clang --analyze` on touched files;
  `kernel-lint` bots in 0-day will run them anyway — fix before they report.

## Documentation and ABI obligations
- New sysfs attributes: document under `Documentation/ABI/` (or the attribute's
  `DEVICE_ATTR_WO`-style doc mechanism per subsystem rules); undocumented sysfs is a
  review reject in most trees.
- Device-tree bindings: YAML schema + `dt_binding_check` → c-kernel-platform-drivers.
- New ioctls: a header in `include/uapi/` + `Documentation/userspace-api/` entry; run
  `scripts/checkincludes`/`hdrtest` — uapi headers must be self-contained →
  c-kernel-char-devices.
- Kconfig help text is user-facing documentation: one-line summary, what saying M means,
  dependencies → c-kernel-build-and-configuration.

## Review interaction
- Treat every review comment as a test of understanding: restate the concern, show the
  fix, re-run the gates, resend. Never argue from "works on my machine" — attach the
  reproducer or the lockdep log → c-kernel-debugging-tracing.
- Reviewers who gave feedback on v1 get CC on v2 even if not on MAINTAINERS.
- If a reviewer requests a redesign you disagree with, ask the question on-list (design
  decisions live in the thread, not in private mail) — the thread is the documentation.

## Rules
- Never send HTML mail, quoted-printable patches, or attachments; plain text only.
- Never squash unrelated changes into one patch or break bisectability between patches.
- Never add tags (Reviewed-by, Tested-by) you did not earn or were not given.
- Never submit without checkpatch-clean and a build pass; bots will say it louder.
- Always keep the whole list on replies (reply-all to the list), never take it private.
- Always include Documentation/ABI or binding updates in the same series as the feature.

## Done when
- `get_maintainer.pl` recipients all received the series; no patch bounced.
- checkpatch reports zero errors on every patch; `W=1` build and subsystem tests pass
  locally before sending.
- The series builds and passes tests at each individual commit (bisectability verified
  with `git rebase -x 'make'`).
- Review thread fully addressed in the next revision with a written changelog.
- After merge: the patch appears in the subsystem tree or `linux-next`, and no 0-day bot
  report names your files.
