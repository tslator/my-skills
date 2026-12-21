---
name: web-new-project
description: Use when the user asks to start a new web project without narrowing scope. Orchestrates foundation, practices, templating, htmx, styling, security, testing, and delivery into a profile-selected starter. Not for existing-project setup work (see web-project-setup).
---

<!-- skill-type: orchestrator -->

# Web New Project (Orchestrator)

## Scope
In: collecting inputs once, applying sub-skills in dependency order, verifying the result, reporting.
Out (see sub-skills): all content detail — layout, template engine, htmx wiring, CSS strategy, security headers, test setup, asset delivery — is owned by the skills listed below, not by this skill.

## Workflow
1. **Collect inputs once**: project name, server stack (language/framework), project type (prototype / application / service with live updates), deployment target, whether realtime updates are required. Infer what can be inferred; ask for the rest in a single round.
   - Defaults when unanswered: project type → application; deployment target → single Linux server behind a reverse proxy; realtime → no (omit web-realtime-updates).
   - Sub-skills must not re-ask inputs collected here.
2. **Select a profile** from the table below. A handoff is **required** when the
   profile names it, **optional** only when its condition is true, and **routing**
   when the request belongs to one narrowed owner.
3. **Apply selected skills in order** (tools and configs are owned by each skill):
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
4. **Verify only selected gates**: fresh clone and the documented setup command
   always; page render for every web UI profile; htmx and browser tests only when
   selected; security headers only with web-frontend-security. A gate excluded from
   the selected profile is not applicable rather than silently required.
5. **Report** created artifacts, every optional outcome, and any missing skill.

## Profiles
| Profile | Required skills and gates | Optional skills |
|---|---|---|
| `prototype` | web-project-setup, web-frontend-practices, web-templating; setup and page render pass | web-htmx when one dynamic interaction is part of the prototype |
| `standard` (default) | prototype skills plus web-htmx, web-styling, web-build-and-delivery, web-frontend-security, web-frontend-testing; setup, interaction, headers, and browser tests pass | web-alpine-js for client-only state; web-realtime-updates when realtime is requested |
| `realtime-service` | every standard required skill plus web-realtime-updates; reconnect and browser behavior pass | web-alpine-js for client-only state |

Routing: pure API/library requests are outside this UI bootstrap. Existing-project
setup goes to web-project-setup; narrowed styling, security, or testing requests go
to web-styling, web-frontend-security, or web-frontend-testing.

## Failure modes
- **Profile inflation:** a prototype is built with the `standard` profile and inherits CSP, browser-test, and build gates it does not yet need. Select the smallest profile that matches the stated project type.
- **"Internal means no security":** security is skipped because the app is internal. The `standard` profile still requires web-frontend-security; excluding it needs an explicit recorded decision.
- **Scope creep:** a styling-only or testing-only request is handled as a full new project. Route it to the narrowed owner instead.
- **Realtime by default:** realtime is enabled without being asked, adding reconnect behavior nobody tests. Enable it only when the user states realtime is required.

## Rules
- Never inline content owned by a sub-skill (tool names, config snippets, command flags) in this skill or in the generated project beyond what the sub-skills prescribe.
- Inputs collected in step 1 are never re-asked by sub-skills.
- If a required or selected-optional skill is unavailable, stop at its ownership
  boundary and report the blocked handoff. Do not recreate its conventions ad hoc.
- Do not silently expand scope: a request that names one concern (styling, security, testing) is not a new-project request.

## Done when
- A fresh clone completes setup and the selected profile's page gate passes.
- htmx behavior, security headers, realtime behavior, and browser tests pass only
  when required by the selected profile.
- The report names the profile, every artifact, every optional outcome, and any
  blocked handoff.
