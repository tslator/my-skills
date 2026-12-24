#!/usr/bin/env python3
"""Validate the BARR-C:2018 rule lookup used by c-code-review-barr."""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LOOKUP = ROOT / "c-skills/c-code-review-barr/references/barr-c-2018.yaml"

ENFORCEMENT = {"mandatory", "preferred", "project-customizable"}
REPORT_LEVELS = {"violation", "warning", "concern", "deviation", "not-assessable"}
REQUIRED = {"id", "section", "page", "enforcement", "summary", "report_level", "checks", "remediation"}


def main() -> int:
    errors: list[str] = []
    if not LOOKUP.is_file():
        print(f"FAIL: missing {LOOKUP.relative_to(ROOT)}")
        return 1

    try:
        catalog = yaml.safe_load(LOOKUP.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"FAIL: invalid YAML: {exc}")
        return 1

    if not isinstance(catalog, dict) or catalog.get("edition") != "BARR-C:2018":
        errors.append("edition must be BARR-C:2018")

    rules = catalog.get("rules") if isinstance(catalog, dict) else None
    if not isinstance(rules, list) or not rules:
        errors.append("rules must be a non-empty list")
        rules = []

    seen: set[str] = set()
    for index, rule in enumerate(rules, 1):
        label = f"rule[{index}]"
        if not isinstance(rule, dict):
            errors.append(f"{label}: expected a mapping")
            continue
        missing = sorted(REQUIRED - rule.keys())
        if missing:
            errors.append(f"{label}: missing fields: {', '.join(missing)}")

        rule_id = rule.get("id")
        if not isinstance(rule_id, str) or not rule_id:
            errors.append(f"{label}: id must be a non-empty string")
        else:
            label = rule_id
            if rule_id in seen:
                errors.append(f"{label}: duplicate rule id")
            seen.add(rule_id)

        if not isinstance(rule.get("section"), str) or not rule["section"].strip():
            errors.append(f"{label}: section must be non-empty")
        if not isinstance(rule.get("page"), int) or isinstance(rule.get("page"), bool) or rule["page"] < 1:
            errors.append(f"{label}: page must be a positive integer")
        if rule.get("enforcement") not in ENFORCEMENT:
            errors.append(f"{label}: invalid enforcement {rule.get('enforcement')!r}")
        if rule.get("report_level") not in REPORT_LEVELS:
            errors.append(f"{label}: invalid report_level {rule.get('report_level')!r}")
        for field in ("summary", "remediation"):
            if not isinstance(rule.get(field), str) or not rule[field].strip():
                errors.append(f"{label}: {field} must be non-empty")
        if not isinstance(rule.get("checks"), list) or not rule["checks"]:
            errors.append(f"{label}: checks must be a non-empty list")
        elif not all(isinstance(item, str) and item.strip() for item in rule["checks"]):
            errors.append(f"{label}: every check must be a non-empty string")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1

    print(f"PASS: {LOOKUP.relative_to(ROOT)} contains {len(seen)} unique BARR-C rule entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
