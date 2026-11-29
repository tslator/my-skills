---
name: web-project-setup
description: Use when establishing a web project's layout, tooling configuration, and local development loop. Covers directory layout, static asset pipeline choice, dev server and reload, environment separation. Not for a complete bootstrap (see web-new-project), bundler and CDN mechanics (see web-build-and-delivery), interactivity tier decisions (see web-frontend-practices).
---

# Project Setup

## Scope
In: repository and directory layout, tooling configuration files, the local dev server and reload loop, static asset pipeline *choice*, dev/staging/prod environment separation.
Out (see other skills): full new-project bootstrap → web-new-project; how assets are built, fingerprinted, and shipped → web-build-and-delivery; interactivity tier and library decisions → web-frontend-practices; template engine choice → web-templating; secrets and security headers → web-frontend-security.

## Workflow
1. **Lay out the repository** from the template below; adjust names to the framework's conventions rather than inventing new ones.
2. **Record the stack decisions** in the README: backend framework, template engine (web-templating), interactivity tier (web-frontend-practices), asset delivery mode (web-build-and-delivery). Later sessions read this file instead of re-deciding.
3. **Stand up the dev loop**: framework dev server with auto-reload for Python/Go/Ruby code, plus the cheapest reload for static assets (server reload, or a file watcher only if editing CSS/JS constantly). No production-grade server in dev.
4. **Choose the static asset pipeline** (delegated decision): default no-build, vendored scripts, static dir served directly — mechanics and fingerprinting are owned by web-build-and-delivery; record the choice here.
5. **Separate environments by config, not code branches**: one app, config from environment variables; `.env` for local values, committed `.env.example` documenting every key.
6. **Verify**: fresh clone → copy `.env.example` → one documented command starts the dev server with reload working; `git status` is clean (no secrets, no local DB files tracked).

## Directory layout
```
project/
├── app/                  # application code (or flaskapp/, internal/, ...)
├── templates/            # server-rendered templates (web-templating)
├── static/
│   ├── css/
│   ├── js/
│   └── vendor/           # pinned third-party scripts (web-build-and-delivery)
├── tests/
├── .env.example          # every config key, no values
├── .env                  # local values — gitignored
└── README.md             # stack decisions + one-command dev start
```
- One obvious home per concern; if the framework prescribes a layout, follow it and note deviations in the README.
- `.gitignore` from day one: `.env`, virtualenvs/`node_modules`, build output, local databases.

## Dev server and reload loop
| Stack | Dev command | Reload behavior |
|---|---|---|
| Flask | `flask --app app run --debug` | auto-reload on Python change |
| FastAPI/uvicorn | `uvicorn app.main:app --reload` | auto-reload on Python change |
| Go | `go run ./cmd/web` (or air) | rerun on change; air for watch mode |
| Rails | `bin/rails server` | eager reload of changed files |

- The README documents exactly one dev command; anything more (workers, mail catcher) goes in a `make dev` target or compose file.
- Dev-only affordances (debug toolbar, verbose logs, template auto-reload) must be gated on the environment flag, never shipped to prod.

## Environment separation
| Env | Config source | Database | Logs/metrics |
|---|---|---|---|
| dev | `.env` (local, gitignored) | local or container | console, verbose |
| staging | platform env vars/secrets store | isolated copy or seed data | same shape as prod |
| prod | platform env vars/secrets store | production | structured, sampled |

- Same build artifact across staging and prod; only environment variables differ — no `if staging` branches in code.
- Config keys (port, database URL, secret key, base URL) are read from the environment with no hardcoded fallback secrets; a missing required key fails fast at startup with a named error.
- `.env.example` is updated in the same change that adds a key; CI can diff it against the code's reads.

## Rules
- Never commit `.env`, secrets, or local databases; `.env.example` carries keys with placeholder values only.
- One dev command, documented in the README; extra steps are scripted, not prose-only.
- Environment differences are config-only; no code branches on environment name outside framework bootstrap.
- Asset mechanics (fingerprinting, CDN, bundler config) are decided per web-build-and-delivery — do not restate or improvise them here.
- Dev debug features are gated on the environment flag; a prod process must refuse to start with debug enabled.

## Done when
- Fresh clone + `.env.example` copy + the single documented command yields a running dev server with reload.
- README records stack decisions (engine, tier, asset mode) and the dev command.
- `git status` is clean after a local run; no secrets or generated files tracked.
- Staging and prod consume the same artifact and differ only by environment variables.
