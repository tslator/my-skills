---
name: web-new-project
description: Use when the user asks to start a new web project without narrowing scope. Orchestrates project foundation, practices, templating, htmx, styling, security, testing, and delivery skills into a complete starter. Not for a single concern (use the matching skill) or existing-project setup work (see web-project-setup).
---

# Web New Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the result, reporting.
Out (see sub-skills): all content detail — layout, template engine, htmx wiring, CSS strategy, security headers, test setup, asset delivery — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project name, server stack (language/framework), project type (prototype / application / service with live updates), deployment target, whether realtime updates are required. Infer what can be inferred; ask for the rest in a single round.
   - Defaults when unanswered: project type → application; deployment target → single Linux server behind a reverse proxy; realtime → no (omit web-realtime-updates).
   - Sub-skills must not re-ask inputs collected here.
2. **Apply skills in order** (tools and configs are owned by each sub-skill; this list names skills only):
   1. web-project-setup — directory layout, dev server, reload loop, environment separation
   2. web-frontend-practices — baseline decisions for how much client-side technology the UI needs
   3. web-templating — template engine choice, fragment-vs-full-page contract
   4. web-htmx — hypermedia interactions built on the fragment contract
   5. web-styling — CSS architecture for the pages htmx drives
   6. web-alpine-js (optional, if client-only state exists)
   7. web-build-and-delivery — asset build/delivery choice consistent with the dev loop
   8. web-frontend-security — CSP, CSRF, cookie flags, response headers
   9. web-frontend-testing — end-to-end flows over the swapped UI
   10. web-realtime-updates (optional, only when realtime → yes)
   Ordering rationale: foundation and practices precede templating because the fragment contract shapes everything downstream; security and testing come last so they exercise the finished stack.
3. **Verify**: fresh clone → documented setup commands → pages render, an htmx interaction works end to end, security headers present, tests pass locally.
4. **Report** what was created and which optional skills were skipped and why.

## Profiles
- prototype: steps 1–4 only (throwaway demo: steps 1–3 acceptable when no htmx interaction is needed yet).
- standard (default for "new web project"): steps 1–9; add step 6 only when client-only state exists; add step 10 only for realtime.
- realtime service: steps 1–10 with step 10 mandatory.
- For libraries-style pure APIs, this orchestrator does not apply — the user narrowed scope away from a web UI; use the matching single skill instead.

## Rules
- Never inline content owned by a sub-skill (tool names, config snippets, command flags) in this skill or in the generated project beyond what the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- If a referenced sub-skill is not installed, perform its step from your own knowledge and flag the gap in the report.
- Do not silently expand scope: a request that names one concern (styling, security, testing) is not a new-project request.

## Done when
- A fresh clone completes setup with the documented commands; pages render and one htmx interaction works end to end.
- Security headers are present in responses and the test suite passes locally.
- The report lists every created artifact, every optional skill skipped, and its reason.
