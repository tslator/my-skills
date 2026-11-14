---
name: python-configuration-management
description: Use when managing application settings across environments. Covers environment variables, layered config files, settings validation with pydantic-settings/attrs, defaults and overrides. Not for secret storage or rotation (see python-application-security), test-time configuration (see python-test-fixtures-and-mocking), payload schemas (see python-api-development).
---

# Python Configuration Management

## Scope
In: typed settings models, layering (defaults → file → env → CLI), env-var conventions, startup validation, per-environment profiles.
Out (see other skills): secret storage and rotation → python-application-security; test-time configuration and fixtures → python-test-fixtures-and-mocking; request/response payload schemas → python-api-development; the runtime contract the platform injects → python-deployment.

## Workflow
1. **Define one typed Settings model** — the single entry point for every setting. Default tool: `pydantic-settings`; use attrs/dataclass + an explicit loader only when the project already avoids pydantic (see python-dependency-management for toolchain continuity).
2. **Layer sources in this precedence** (highest wins):

   | Layer | Source | Role |
   |---|---|---|
   | 4 | CLI overrides | explicit per-run overrides for operators |
   | 3 | Environment variables | the per-environment mechanism (prod/staging/dev) |
   | 2 | Config file (`config.toml`, local `.env`) | local dev convenience only |
   | 1 | Code defaults | safe values for local development |

3. **Name env vars by convention**: `APP_SECTION_FIELD` in upper snake case (`MYAPP_DB_POOL_SIZE`), declared via `env_prefix` / `env_nested_delimiter`, and documented in a settings table in the README.
4. **Load and validate once at startup.** Build the Settings object in the composition root, pass it explicitly to collaborators, and fail fast: validation must report *all* problems in one message, not the first one.
5. **Distinguish environments by injected values, never by branching on an environment name in business code.** If code needs to know the environment, it asks the settings object for a typed field with a small allowed set (`Literal["dev","staging","prod"]`).
6. **Keep secrets out of config files.** Settings may hold a secret *reference* (path, env var name, secret-store URI); the values themselves belong to python-application-security.
7. **Verify**: boot with a missing or invalid setting and confirm one aggregated error; boot with only defaults and confirm the app starts locally.

## Configuration example
```python
# myapp/settings.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MYAPP_", env_nested_delimiter="__", env_file=".env"
    )

    environment: Literal["dev", "staging", "prod"] = "dev"
    db: DbSettings                      # nested model → MYAPP_DB__POOL_SIZE

settings: Settings | None = None

def load_settings() -> Settings:        # called once, in the composition root
    return Settings()                   # raises with ALL field errors aggregated
```

## .env hygiene
- Commit `.env.example` listing every setting with a non-secret sample value; keep it in sync with the model.
- `.env` holds local-dev values only and is gitignored — never a place for real credentials.

## Rules
- Never read `os.environ` outside the settings module; business code receives the settings object as a parameter.
- Every setting has a type and either a safe default or is explicitly required (no silent `None` defaults for things that must be set).
- Never commit `.env` or any secret value; config references secrets, never stores them.
- No `if settings.environment == "prod"` branches outside infrastructure wiring at the composition root.
- Settings are immutable after startup (`frozen` model); runtime mutation is a bug.

## Done when
- Every tunable value in the app traces to a field on the Settings model; grep finds no `os.environ` outside the settings module.
- Startup validation reports all missing/invalid settings in one aggregated error.
- `.env.example` lists every setting and matches the model; `.env` is gitignored.
- README documents the env-var table and the precedence order.
