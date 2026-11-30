# Skill Library Improvement Plan

Status: proposed. Source: expert review of skill contents and organization
(session of 2026-11-30).

## Goal

Fix content errors, expand the validator so it catches structural and
metadata drift, reduce overlap between adjacent skills, and add behavioral
tests for routing. Keep the existing harness compatibility model unchanged.

## Non-goals

- Adding new subject areas or skills.
- Changing the installer or harness integration.
- Changing command syntax beyond what a content fix requires.

## Work items

### A. Content fixes

1. **Rename `SystemError` to `SystemLevelError`.**
   - File: `python-skills/python-error-handling/SKILL.md`, lines 28 and 31
     (class name and its use in `QuoteUnavailable`).
   - Reason: `SystemError` shadows a Python builtin and misleads readers.
   - Verify: repo-wide grep finds no remaining `SystemError` in skill text.

2. **Replace the unverified kernel checkpatch invocation.**
   - File: `c-skills/c-kernel-module-basics/SKILL.md`, step 5 (line 27).
   - Current: `make cross_tree=... checkpatch`. No such target is documented
     upstream.
   - Replace with `scripts/checkpatch.pl --strict` using `-f` for kernel
     source files or `--no-tree` for out-of-tree modules, and `--root=PATH`
     when run outside the kernel root.

3. **Correct the Lindent claim.**
   - File: `c-skills/c-kernel-module-basics/SKILL.md`, line 84.
   - Current wording implies whitespace-only changes. Upstream
     `scripts/Lindent` wraps GNU indent with kernel options and rewraps code.
   - Use: "reformats via GNU indent; review the diff before committing."

4. **Point fleet orchestration at the herdr skill.**
   - File: `fleet-skills/fleet-orchestrator/SKILL.md`, Workflow steps 2 and 3
     and the Monitor section.
   - Replace hard-coded herdr command syntax with a pointer to the herdr skill.
     Keep the bd commands in place.
   - Also review `fleet-skills/fleet-bead-pilot` for the same duplication.

### B. Validator expansion (`scripts/check_skills.py`)

Add these checks, each with focused cases in
`scripts/tests/test_check_skills.py`. Reuse the existing `skill_text` fixture
helper.

1. Required headings from `SKILL_TEMPLATE.md` (`## Done when`, `## Rules`,
   `## Workflow`, and the others the template lists).
2. Description formula: `Use when <trigger>. Covers <X>. Not for <Z> (see <slug>).`
   and a length limit.
3. Description uniqueness across all skills.
4. Brief-vs-frontmatter consistency: taxonomy Brief descriptions are generated
   from SKILL.md frontmatter (`check_skills.py --sync`); the validator fails on
   stale briefs.
5. Taxonomy status values limited to `ready`, `planned`, `draft`, `deprecated`.
6. Every orchestrator named in the validator constants exists in the taxonomy.
7. README skill counts match the taxonomy.

Known baseline to triage before enforcing: grep shows `## Done when` and
`## Rules` in 229 of about 230 skill files, and `## Workflow` in 230. Decide
whether to fix the missing sections or relax the rule for the outlier.

### C. Organization

1. Add routing tables for overlapping clusters:
   - python testing
   - python async, parallel, background, and messaging
   - deployment vs configuration
2. Make each "Not for … (see …)" clause name the owning slug exactly.
3. Decide whether `dist/catalog/` stays in version control. Options: keep it
   and check it in the validator, or generate it in CI and ignore it.
4. Decide whether README counts are generated from the taxonomy.
5. Remove the BOM from `python-skills/taxonomy.csv` if the parser does not
   need it.

### D. Testing and content depth

1. Trigger-case set for python and fleet skills: prompt → expected skill.
   Run it through a small runner that uses the description text.
2. Behavioral tests beyond the current meta engineering-brief tests.
3. Expand thin skills where the validator's line-count range (60–120) is the
   only constraint being met.

## Validation

- `python3 scripts/check_skills.py` passes, or each new failure is triaged
  and recorded.
- `python3 -m unittest discover scripts/tests` passes with the new cases.
- Repo-wide grep confirms no `SystemError` remains in skill text.
- `dist/` is regenerated only if skill content changed and the decision in
  C.3 keeps it tracked.

## Open decisions

1. Keep or drop `dist/catalog/` from version control (C.3).
2. Generate README counts or keep them hand-maintained (C.4).
3. Fix or relax the one skill missing required sections (B.2).

## Status tracking

Track implementation with `bd` beads, one per work item (A1–D3). Do not
commit or push without explicit approval.
