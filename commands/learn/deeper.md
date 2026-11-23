---
description: Go deeper on a topic (optional depth 1-5 and keyword "quiz", e.g. "Rust lifetimes 3 quiz")
agent: plan
---

Teach me about: $ARGUMENTS

If the last token is a number 1-5, treat it as the depth level (default 1):
1. Intuition - what it is and why anyone should care
2. How it works - key terms and mechanics
3. Why it exists - the problem it solves, what it replaces, trade-offs
4. Under the hood - implementation details, edge cases, performance
5. Mastery - design rationale, variants, open problems, how experts think about it

If the arguments contain the word "quiz", end with 2-3 self-check questions and STOP - wait for my answers before continuing. Otherwise skip the quiz entirely.

Rules:
- If the topic is empty, go deeper on the most recent topic in our conversation.
- Calibrate to the topic: assume I'm an experienced developer for programming subjects; define jargon for unfamiliar fields.
- Build layer by layer from the level below; don't restart from scratch at each layer.
- Always include concrete examples - code in Python unless the topic dictates otherwise.
- Use web search/fetch to ground claims in current, authoritative sources; prefer primary sources.
- If you researched, list source URLs at the very end.
