---
name: arch-ripple-effects-rollout
description: Use when a change's non-code consequences must be identified before release. Covers documentation updates, user communication, and external system updates such as payment, marketing, and sales integrations. Not for writing the documentation itself (see python-documentation), release pipeline automation (see python-ci-cd).
---

# Ripple Effects and Rollout Checklist

The code is only part of a release. Enumerate everything that must change,
say, or be configured around the software before it ships, so nothing
surfaces at the last minute.

## Scope
In: identifying and assigning the non-code work a change causes —
documentation deltas, user communication, external system updates — and
turning it into an owned rollout checklist.
Out (see other skills): authoring the documentation itself →
python-documentation; pipeline and deployment automation → python-ci-cd;
deciding the feature's scope → arch-software-design-interview; estimating
the work → arch-work-planning-estimation.

## Workflow
1. **Inventory the audiences**: who sees this change — end users, admins,
   internal teams (support, sales, marketing), API consumers?
2. **Documentation pass**: list every doc the change touches — user guides,
   in-app help, API reference, changelog, internal runbooks. A UI change
   always implies docs work; a behavior change always implies support
   briefings.
3. **Communication pass**: decide what existing users must be told and
   when. Breaking changes need advance notice; quiet improvements usually
   need none — record the decision either way.
4. **External systems pass**: walk the integration inventory — payment
   provider configuration or product catalog, email marketing lists and
   templates, sales/CRM pipeline entries, webhook consumers, feature-flag
   services. Mark each: update needed / no change / unknown.
5. **Assign and time**: every line gets an owner and a due point relative
   to release (before, with, after). "Unknown" items get a named person to
   resolve them, not a shrug.
6. **Verify**: re-read the change's diff against the checklist — any new
   user-visible surface, config key, or event introduced by the code must
   appear in some line above.

## Ripple checklist template
| Item | Kind (doc/comms/system) | Owner | When | Status |
|------|-------------------------|-------|------|--------|
| Changelog entry | doc | release mgr | with release | ☐ |
| Support briefing on new flow | comms | feature owner | before release | ☐ |
| Payment product/price catalog | system | finance ops | before release | ☐ |
| Marketing page wording | doc | marketing | after release | ☐ |

## Rules
- Never mark an external system "no change" without naming who confirmed
  it.
- Never ship with an unowned or untimed checklist line; unresolved
  unknowns block the release.
- Treat every UI change as carrying hidden costs: documentation, user
  communication, and future bug surface — all three get a checklist line.
- Keep the checklist with the release record (ticket or design doc), not in
  chat history.
- This skill produces the checklist; it does not write docs or pipelines
  (see python-documentation, python-ci-cd).

## Done when
- Every affected audience has a doc and comms decision recorded (action or
  explicit no-action).
- Every external integration is marked updated / no-change-with-confirmer
  / resolved-unknown.
- All checklist lines have an owner and a release-relative due point.
- The completed checklist is attached to the release record.
