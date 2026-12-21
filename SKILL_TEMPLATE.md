# SKILL.md Template

Template for every skill in this repository. Copy the skeleton below into
`<subject>-skills/<slug>/SKILL.md` and fill it in. Delete guidance comments
(`> ...`) and any optional sections you do not need.

Conventions this template enforces:

- **Slug**: kebab-case directory name prefixed with the subject (`python-`
  inside `python-skills/`, `rust-` inside `rust-skills/`, …), derived from the
  taxonomy `Skill` column; drop a redundant leading subject word
  (`Python language practices` → `python-language-practices`).
- **Description formula** (drives skill selection — keep it exact):
  `Use when <trigger>. Covers <X, Y>. Not for <Z> (see <skill-slug>).`
  Every "Not for" clause must name the skill that owns the excluded concern.
  Quote descriptions containing `: ` or ` #` so they remain valid YAML.
- **Cross-references**: always by slug, never by prose description.
- **Bundled files**: use a single-line relative Markdown link such as
  `[guide](references/guide.md)`, or an inline code path starting with
  `references/`, `./references/`, `./scripts/`, or `./resources/`. Paths are
  relative to the skill directory, must match exact case, and must be files
  included in the HTTP catalog. Do not use `..`, hidden paths, or
  `__pycache__`. Fenced examples, external URLs, and project paths such as
  `scripts/checkpatch.pl` are not checked as bundled files.
- **Length**: aim for 60–120 lines. If a section needs more, the skill is
  probably two skills — split it and link both ways.

## Skeleton

```markdown
---
name: <slug>
description: Use when <trigger condition>. Covers <X, Y>. Not for <Z> (see <other-skill>).
---

# <Title Case Title>

## Scope
In: <what this skill does, one line each>.
Out (see other skills): <concern> → <owning-slug>, <concern> → <owning-slug>.

## Workflow
1. **<Step>**: <action with the decision rule, not just the command>.
2. **<Step>**
   - <sub-rule if the step has branches>
3. **Verify**: <how to prove it worked>.

## <Topic section>
<Reference content the workflow depends on: layouts, minimal config
examples, command blocks, decision tables. One section per topic; name them
after the decision they support.>

## Rules
- <Hard constraints an agent must not violate. Prefer "Never X" / "Prefer Y"
  phrasing. These are checked after the workflow, so they must be testable.>

## Done when
- <Observable, checkable completion criteria. A fresh session must be able to
  verify each one without asking questions.>
```

## Section guidance

| Section | Required | Notes |
|---|---|---|
| Frontmatter | yes | `name` must equal the directory name. `description` follows the formula; it is the only text used for skill selection. |
| Scope | yes | The In/Out split is the contract with adjacent skills. Every Out entry names an owner. |
| Workflow | yes | Numbered, imperative, with decision rules. "Clarify X: ask only if it can't be inferred" is a rule; "figure out the project type" is not. |
| Topic sections | optional | Layouts, config samples, command references. Keep tool defaults explicit and note fallbacks. |
| Rules | yes | Hard constraints and policy (e.g., "never install into system Python"). |
| Done when | yes | Completion gate. Each bullet is independently checkable. |

## Orchestration skills

An orchestrator (e.g., `python-new-project`) keeps the same skeleton but:

- Place `<!-- skill-type: orchestrator -->` on its own line immediately after
  the frontmatter, before the title. This marker exempts the skill from the
  60–120 line limit and the `Covers`/`Not for` description clauses; `Use when`
  and all other checks still apply.
- Workflow steps are *apply skill X*, in dependency order — never inline
  content owned by sub-skills (no tool names, no config snippets).
- Add a **Profiles** section mapping project type × depth, and state defaults
  for inputs the user did not provide.
- Add the rule: inputs collected once are never re-asked by sub-skills.
