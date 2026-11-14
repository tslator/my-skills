# Agent Skills Library

A curated library of agent skills, organized by subject area. Each skill is a
self-contained `SKILL.md` that teaches an agent a specific workflow, following
a shared authoring convention so adjacent skills never double-trigger.

## Layout

```
<subject>-skills/           # one folder per subject area
├── taxonomy.csv            # inventory: Classification, Skill, Slug, Status, Depends-on, Brief description
└── <slug>/
    └── SKILL.md            # the skill itself (frontmatter name == directory name)
SKILL_TEMPLATE.md           # skeleton + authoring rules every skill is built from
scripts/check_skills.py     # repository validator
```

Current subject areas:

- `python-skills/` — Python development (45 skills, see `python-skills/taxonomy.csv`)

## Conventions

Authoring rules (slug naming, the `Use when … Covers … Not for …` description
formula, cross-references by slug, 60–120 line limit) are defined in
`AGENTS.md` § Skill Authoring Conventions and enforced by `SKILL_TEMPLATE.md`.

## Adding a new subject area

1. Create `<subject>-skills/` with a `taxonomy.csv` using the same columns as
   `python-skills/taxonomy.csv`.
2. Derive each skill's slug from the taxonomy `Skill` column with the subject
   prefix (e.g. `rust-skills/rust-error-handling`).
3. Create each skill from `SKILL_TEMPLATE.md`.
4. Run the validator (below) — it discovers every `*-skills/` folder
   automatically.

## Validation

```bash
python3 scripts/check_skills.py
```

Checks layout, frontmatter, description formula, length, cross-references, and
taxonomy↔directory sync for every subject area. Run it after any skill change.

## Installer contract (planned)

This repository is the source of truth for a planned installer that lets
developers select individual skills or subject-area groups, install them into
a specific agent framework, and update them later as new capabilities are
added. The installer relies on:

- stable `<subject>-skills/<slug>/` paths and slug names,
- `taxonomy.csv` as the machine-readable catalog (grouping, status,
  dependencies),
- cross-references expressed as slugs, so the installer can resolve and
  install dependency closures.

Keep these invariants intact (the validator enforces them) so the installer can
be built against the layout without migration.
