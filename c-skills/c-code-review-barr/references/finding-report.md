# BARR-C Finding Report Template

## Report header

```yaml
standard: "BARR-C:2018"
scope:
  snapshot: "<commit or source identifier>"
  files: ["<tracked source or header file>"]
  excluded: ["<generated, vendored, or omitted path>"]
target:
  c_standard: "<C99 or project override>"
  toolchain: "<compiler and target>"
  quantity_overrides: {}
deviations:
  register: "<path or not supplied>"
coverage:
  rule_groups: ["general", "comments", "whitespace", "modules", "types",
               "procedures", "variables", "statements"]
  not_assessable: ["<rule or platform evidence missing>"]
```

## Finding record

```markdown
### V-001: [VIOLATION] Rule 7.2.a

- **Location:** `src/device.c:42`
- **Evidence:** `result` is read before assignment on the reachable error path.
- **Risk:** The variable may have an uninitialized or target-dependent value.
- **Remediation:** Initialize `result` or assign it on every path before use.
- **Deviation:** No approved project or code-level deviation found.
- **Confidence:** high
- **Coverage:** source and control-flow evidence available.
```

Use identifiers `V-`, `W-`, `C-`, `D-`, and `N-` for violations, warnings, concerns,
deviations, and not-assessable items. Keep each finding on one rule ID and one exact source
location when possible. Reference a repeated pattern only once if a single remediation covers it.

## Summary

```markdown
## Summary

- Violations: 1
- Warnings: 0
- Concerns: 1
- Documented deviations: 0
- Not-assessable: 1

The review covered the source files and rule groups listed above. It does not claim full
BARR-C compliance and does not assess excluded or target-dependent code without evidence.
```

## Finding class rules

- `violation`: mandatory lookup text contradicted by source evidence.
- `warning`: preferred or project-customizable text not met.
- `concern`: likely issue but missing project or platform context makes it uncertain.
- `deviation`: mandatory text contradicted only with a traceable approved exception.
- `not-assessable`: target layout, build flags, source, or compiler evidence is unavailable.

Do not convert a missing local deviation register into approval. If a deviation may exist, state
that it was not verified and use `concern` or `not-assessable` rather than `deviation`.
