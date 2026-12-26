# Agent Skills Library

A curated library of agent skills, organized by subject area. Each skill is a
self-contained `SKILL.md` that teaches an agent a specific workflow, following
a shared authoring convention so adjacent skills never double-trigger.

## Getting started

Install skills with `scripts/install_skills.py`. Pick skills by slug, by whole
subject area (`--subject X`), by taxonomy Classification group
(`--group "<Classification>"`), or take everything (`--all`); add
`--with-deps` to also install the transitive `Depends-on` closure from
`taxonomy.csv` (true prerequisites only — `see <slug>` routing references
are not followed). Every install runs `scripts/check_skills.py` first and refuses
to proceed if validation fails, and `--dry-run` prints the plan without
writing anything.

### Project install (default)

Copies skill directories into the consumer project's skills root
(`.opencode/skills/` for the default `opencode` target, or `.github/skills/`
for `copilot`). The project is the current working directory, or pass
`--project DIR` to install from anywhere; skill sources always come from this
repo checkout. `--project DIR` and `--global` are mutually exclusive.

```bash
python3 scripts/install_skills.py install python-error-handling --with-deps
python3 scripts/install_skills.py install --subject python
python3 scripts/install_skills.py install --group "Project foundation"
python3 scripts/install_skills.py install --all --project /path/to/your/project
python3 scripts/install_skills.py install python-error-handling --target copilot --project /path/to/your/project
```

### Global install

Add `--global` to install into your user-level skills root
(`~/.config/opencode/skills/`, respecting `XDG_CONFIG_HOME`, for OpenCode;
`~/.copilot/skills/` for Copilot) instead of the current project:

```bash
python3 scripts/install_skills.py install python-debugging --global
python3 scripts/install_skills.py install python-debugging --target copilot --global
```

For either target, `--home DIR` overrides the home directory used for global
installation. For Copilot, the target is GitHub Copilot's documented skill
locations; other VS Code harnesses may use different locations. In a Dev
Container or remote session, install into the workspace or home on the
execution host. To verify, select the intended session in VS Code, open
**Chat: Open Customizations** → **Skills**, and invoke a skill in a fresh chat.
Discovery does not guarantee automatic selection.

Copilot copies coexist with unrelated skills: only selected destinations are
checked for conflicts. `--force` permits overwriting a selected foreign or
locally modified skill by replacing its entire directory, including extra
files; unrelated skills are not adopted. Project and global copies have
separate lockfiles. Draft skills are installed with a warning;
the OpenCode gate policies do not apply to Copilot. The fleet skills are
manual-invocation only in Copilot (`/fleet-bead-pilot`,
`/fleet-orchestrator`, or `/fleet-review-trio`) and require their documented OpenCode/Herdr environment.

### Zero-copy install (`enable` / `disable`)

For OpenCode only, instead of copying, `enable` merges this checkout's absolute
`<subject>-skills/` paths into the consumer project's `skills` config array
in `opencode.jsonc` or `opencode.json` (created if the project has none), so
skills are read straight from the checkout and always current. `disable`
removes those entries again. Both are idempotent, preserve comments and
formatting of everything else, and never touch foreign config entries:

```bash
python3 scripts/install_skills.py enable --project /path/to/your/project
python3 scripts/install_skills.py disable --project /path/to/your/project
```

`--config FILE` targets one explicit config file instead of the
project/global discovery (created with a `skills` skeleton if missing), for
environments where the global config lives at a fixed path — e.g. the
opencode-container image uses `/app/.config/opencode/opencode.json`:

```bash
python3 scripts/install_skills.py enable --config /app/.config/opencode/opencode.json
```

`enable` also writes `skill.use` deny policies (the top-level `policies`
array) for taxonomy entries whose `Status` is not `ready`, so gating never
drifts from the `skills` array: a draft or planned skill stays removed from
the catalog even though its directory is enabled. `disable` removes those
statements again. `gate` re-syncs a config after taxonomy changes — adds
denies for non-ready slugs and prunes denies for slugs that became ready —
and never touches foreign policy statements. All skills are currently
`ready`, so gating writes are no-ops today; the mechanism protects future
drafts.

### HTTP catalog install (`catalog`)

For OpenCode hosting-based installs, `catalog` generates an OpenCode V2 HTTP catalog
(`index.json` plus one file tree per skill) into an output directory
(`--out DIR`, default `dist/catalog/`). The directory must be inside this
repo and is regenerated from scratch on each run. Version numbers are content
hashes, so consumer caches refresh when skills change. Generation only —
`catalog` never edits any config file; hosting the directory is your
responsibility. After each run the command prints the serve and config
commands below for you to copy:

```bash
python3 scripts/install_skills.py catalog                 # -> dist/catalog/
python3 scripts/install_skills.py catalog --subject python --out dist/py-catalog
```

**Serve it.** `scripts/serve.sh` wraps `python3 -m http.server` for the
catalog directory (`-p/--port`, default 4000; `-d/--dir`, default
`dist/catalog`); any static HTTP server works. OpenCode downloads
`<base-url>/index.json` then each file from `<base-url>/<name>/<file>`, so
serving the catalog directory as the web root keeps the required same-origin
paths intact:

```bash
scripts/serve.sh -p 8000                  # serves dist/catalog on :8000
python3 -m http.server 8000 --directory dist/catalog   # equivalent without the script
```

**Point consumers at it.** Add the catalog's base URL to the `skills` array
in the consumer project's `opencode.json(c)` (or the global config). `http(s)`
URLs are loaded as HTTP catalogs, and entries from all discovered config files
are combined rather than replaced:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": [
    "http://localhost:8000/" // base URL of the hosted catalog
  ]
}
```

**Running the consumer in a container?** `localhost` inside a container is the
container itself, not the host serving the catalog. Run the agent with a host
alias (engine-portable), e.g. `opencode-container --host-access --beads
--herdr`, and set the catalog URL to the engine's host name instead:

- podman: `http://host.containers.internal:8000/`
- docker: `http://host.docker.internal:8000/`

Downside: the alias name differs per engine, and the flag must be passed on
every run.

Re-run `catalog` after skill changes; the content-hash versions change with
the files, so consumers refresh their caches automatically.

### Managing installed skills

Copied installs are tracked in a lockfile beside the skills root, so the
installer only ever touches its own files:

- `list [--subject X]` — catalog view with per-skill install status.
- `status` — reports each managed skill as missing / drifted / outdated / up-to-date.
- `update` — re-copies outdated skills; refuses to overwrite local edits unless `--force`.
- `uninstall <slug>... | --all` — removes installer-managed skills only.

For OpenCode only, `install --agent` additionally generates one
`<subject>-mentor.md` agent file per installed subject area. The `copilot`
target rejects `--agent`, `enable`, `disable`, `gate`, `catalog`, and `--config`;
these features do not have a Copilot implementation. Pass `--target opencode`
or `--target copilot` to select the consumer.

## Live skill-loading smoke tests

`scripts/smoke_skill_loading.py` checks synthetic skills in an isolated
temporary project and home with OpenCode v2. It sends no repository skill
content to the provider. The runtime-neutral expectations are:

| Case | Expected trace |
|---|---|
| Explicit invocation | The requested skill tool call completes with its body. |
| Automatic activation | An unnamed inventory request loads the inventory skill. |
| Overlap | The inventory skill loads; the excluded delivery skill does not. |
| Missing dependency | The dependent skill loads and an attempt to load its absent prerequisite fails. |
| Supporting resource | The loaded skill's referenced guide is read with its expected content. |

This dependency probe observes an agent following a skill instruction; it
does not assert that OpenCode resolves taxonomy `Depends-on` automatically.
Selection is model-dependent, and these synthetic cases do not establish
real-world routing accuracy.

```bash
python3 scripts/smoke_skill_loading.py
python3 scripts/smoke_skill_loading.py --model opencode/big-pickle --trace-dir /tmp/skill-traces
python3 scripts/smoke_skill_loading.py --model provider/model --provider-env PROVIDER_API_KEY --case resource
```

The first command checks discovery and marks model-driven cases blocked.
Supplying `--model` opts in to sending synthetic prompts to that provider;
credentials are not inherited unless named with `--provider-env`. Raw session
messages are saved only with `--trace-dir` and may include runtime metadata.
Each selected case reports PASS, FAIL, or BLOCKED; unselected cases report
NOT RUN. Exit status is 0 only if all selected checks pass, 1 for a failure,
and 2 when checks are blocked without a failure. A missing provider, unavailable
runtime, or omitted model is not a passing test.

## Layout

```
<subject>-skills/           # one folder per subject area
├── taxonomy.csv            # inventory: Classification, Skill, Slug, Status, Depends-on, Brief description
└── <slug>/
    └── SKILL.md            # the skill itself (frontmatter name == directory name)
SKILL_TEMPLATE.md           # skeleton + authoring rules every skill is built from
scripts/check_skills.py     # repository validator
scripts/install_skills.py   # installer (see Getting started)
scripts/serve.sh            # serves a generated catalog over HTTP (see HTTP catalog install)
```

Current subject areas:

- `python-skills/` — Python development (50 skills, see `python-skills/taxonomy.csv`;
  overlap routing in `python-skills/ROUTING.md`)
- `meta-skills/` — library administration, engineering briefs, and reviews
  (3 skills; see `meta-skills/taxonomy.csv`)
- `web-skills/` — web and hypermedia UI development (12 skills,
  see `web-skills/taxonomy.csv`; plan in `docs/web-skills-plan.md`)
- `fleet-skills/` — driving fleets of worker agents with Herdr and Beads
  (3 skills; see `fleet-skills/taxonomy.csv`; plan in
  `docs/fleet-skills-plan.md`)
- `c-skills/` — C development across hosted, Linux, and embedded work (97
  skills; see `c-skills/taxonomy.csv`; plan in
  `docs/c-skills-plan.md`)
- `arch-skills/` — software architecture diagramming and design process:
  planning, notation, free/open-source tooling, rendering infrastructure,
  validation, and design interviews (82
  skills; see `arch-skills/taxonomy.csv`; plan in `docs/arch-skills-plan.md`)
- `cpp-skills/` — C++ development across hosted, Linux, embedded, and
  application work (66 skills; see `cpp-skills/taxonomy.csv`; inventory in
  `docs/cpp_agent_skills.md`)
- `dotnet-skills/` — C# and .NET development (16 skills; see
  `dotnet-skills/taxonomy.csv` and `docs/dotnet-skills-blueprint.md`)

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

To run the test suite, install its dependencies in a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python -m unittest discover -s scripts/tests -v
```

The skill validator does not require these test dependencies:

```bash
python3 scripts/check_skills.py
```

Validation after editing a description: `python3 scripts/check_skills.py --sync`
regenerates each taxonomy Brief description from its SKILL.md frontmatter; the
validator fails when they differ.

Checks layout, frontmatter, description formula, length, cross-references,
declared bundled files and their HTTP catalog availability, and taxonomy↔directory
sync for every subject area. See `SKILL_TEMPLATE.md` for the bundled-file
reference convention. Run it after any skill change.

## Installer contract

This repository is the source of truth for the installer
(`scripts/install_skills.py`, Getting started above), which lets developers
select individual skills or subject-area groups, install them into
a specific agent framework, and update them later as new capabilities are
added. The installer relies on:

- stable `<subject>-skills/<slug>/` paths and slug names,
- `taxonomy.csv` as the machine-readable catalog (grouping, status,
  dependencies),
- cross-references expressed as slugs, so the installer can resolve and
  install dependency closures.

Keep these invariants intact (the validator enforces them) so the installer can
be built against the layout without migration.
