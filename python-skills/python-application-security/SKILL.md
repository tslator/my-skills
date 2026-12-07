---
name: python-application-security
description: Use when handling secrets, validating input at trust boundaries, and preventing common vulnerabilities. Covers secret handling/storage/rotation, input validation design, injection prevention, authentication/authorization patterns, dependency auditing. Not for loading settings across environments (see python-configuration-management), API status-code design (see python-api-development), pipeline secret injection (see python-ci-cd).
---

# Python Application Security

## Scope
In: secret lifecycle, trust-boundary input validation, injection prevention, authn/authz patterns, dependency auditing, secure defaults.
Out (see other skills): settings loading mechanics → python-configuration-management; status codes/contracts → python-api-development; pipeline secret injection → python-ci-cd; framework middleware wiring → python-web-applications.

## Workflow
1. **Secrets live in the environment or a secret manager** — never code, git, or logs (see python-logging-and-observability). One secret per purpose. Rotation policy is written at creation: expiry date plus a runbook. Scanners (gitleaks/detect-secrets) run in pre-commit and CI. A leaked secret is **revoked first**, rotated second — history purging never substitutes for revocation.
2. **Every trust boundary gets a schema.** HTTP, queues, uploads, webhooks, CLI args: pydantic with `extra="forbid"`, length/range bounds, allowlists over denylists; validate before use, not after. Canonicalize paths/URLs before checking them. User-supplied URLs get SSRF treatment: restrict schemes and ports, disable or explicitly validate every redirect, resolve all names again for each redirect, and authorize every resolved address against policy. For the actual outbound connection, connect to the authorized address while retaining the validated hostname for TLS/SNI; do not resolve once for validation and later reconnect by hostname. Re-check the connection at the resolver/network boundary to limit DNS rebinding and time-of-check/time-of-use gaps; use an egress allowlist/proxy where available. URL validation alone is not complete SSRF protection.
3. **Injection prevention by construction:** parameterized queries only (see python-relational-database-access); subprocess list-args (see python-system-automation); no `eval`/`exec`/`pickle.loads` on untrusted bytes (see python-data-serialization); `defusedxml` for XML; autoescape on (see python-web-applications); dynamic `getattr`/`importlib` from user strings only through an explicit allowlist.
4. **Authn primitives:** password hashing is argon2id (bcrypt fallback) with stated parameters — never md5/sha1/plain. Compare secrets/tokens in constant time (`hmac.compare_digest`). Tokens: short-lived access + rotating refresh, signed with a vetted library, algorithm pinned (never accept `none`). Session fixation is prevented by id rotation (see python-web-applications).
5. **Authz is default-deny and centralized:** one policy function/dependency per action; checks are object-level (does this row belong to this user?), not just role-level; privilege changes require re-authentication.
6. **Dependencies are reviewed code.** `pip-audit` (or OSV) gates CI on new criticals; lockfiles pin everything (see python-dependency-management); new deps are name-checked against typosquats and pulled with minimal extras.
7. **Secure defaults everywhere:** TLS with verification on (`verify=False` is test-only), security-headers middleware, no secrets or internals in error responses, rate limits on auth endpoints (see python-nosql-and-caching).
8. **Verify**: secret scan clean in CI; pip-audit green; an authz matrix test (every role × every action, asserting 403s); an injection-payload regression suite.

## Trust-boundary checklist
- Who supplied this value? (network, queue, file, user, another service)
- Is there a schema with bounds and `extra="forbid"`?
- Canonicalized before validation? allowlist, not denylist?
- Could it reach SQL, a shell, a path, a template, a URL fetch?

## Authz matrix test
```python
@pytest.mark.parametrize("role", ["anon", "user", "manager", "admin"])
@pytest.mark.parametrize("action", ACTIONS)
def test_authz_matrix(role, action, client):
    expected = 200 if POLICY.allows(role, action) else 403
    assert as_role(client, role).call(action).status_code == expected
```

## Secret lifecycle
| Phase | Rule |
|---|---|
| Create | env var / secret manager; named per purpose; expiry + runbook recorded |
| Use | read via settings object at startup (see python-configuration-management) |
| Rotate | two-key overlap window (accept old + new) so rotation is zero-downtime |
| Leak | revoke at issuer FIRST → rotate → record incident; git-history purge is last, optional |

## Password & token decisions
```python
from argon2 import PasswordHasher
ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)   # stated params
hashed, needs_rehash = ph.hash(pw), ph.check_needs_rehash(stored)
token_ok = hmac.compare_digest(sig_a, sig_b)                          # constant time
```

## Pre-ship security gate
Before a feature ships, answer these in the design doc or PR — a "no" blocks release:
- Which trust boundaries does this feature add or widen (new endpoint, queue, upload, webhook, third-party callback)? Each has a validated schema (step 2).
- Does it store, transmit, or derive new secrets or tokens? Each follows the lifecycle table above.
- Does it change who can do what? The authz matrix test covers every new role × action pair.
- Does it introduce a new dependency? pip-audit + name/typosquat check + minimal extras.
- **Audit trigger:** new authn/authz code, payment or PII handling, cryptography choices, or a newly internet-exposed surface warrant a dedicated security review before shipping; internal CRUD usually does not. Record the decision either way.

## Rules
- No secret outside env/secret manager; leak protocol = revoke → rotate → document.
- No unvalidated input crosses a trust boundary; no dynamic dispatch on user strings without an allowlist.
- No `eval`/`exec`/`pickle` on untrusted data; parameterized queries only.
- argon2id for passwords; constant-time comparisons for secrets.
- Authz default-deny, object-level, centralized; pip-audit gate stays green.

## Done when
- Secret scanning and pip-audit pass in CI; rotation runbooks exist per secret.
- Authz matrix and injection-payload suites pass for every new surface.
- No hardcoded credentials, no `verify=False`, no unbounded input paths in the diff.
- Token/session choices (expiry, rotation, pinned alg) documented and tested.
