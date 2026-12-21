"""Route trigger prompts to skills by lexical overlap with each trigger.

Usage: python3 -m scripts.check_triggers [CASES_CSV]

Each row has a prompt, case category, expected outcome, and (for routes) the
expected skill slug. A prompt routes to the skill whose description (minus its
``Not for`` exclusions) shares the most stemmed content words with it.
"""

import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from scripts.check_skills import ROOT, parse_frontmatter

DEFAULT_CASES = ROOT / "scripts" / "trigger_cases.csv"
AREAS = (
    "arch-skills",
    "c-skills",
    "cpp-skills",
    "fleet-skills",
    "meta-skills",
    "python-skills",
    "web-skills",
)
CASE_CATEGORIES = frozenset(
    {"positive", "near-match", "overlap", "negative", "ambiguous"}
)
OUTCOMES = frozenset({"route", "no_match", "tie"})
STOP_WORDS = frozenset(
    "a an and are as at be by for from how in into is it of on or our the this to "
    "use when with without that their your do does not only".split()
)


CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def trigger_text(description: str) -> str:
    """Routing text: the description without its Not for exclusions."""
    return description.partition(" Not for ")[0]


def stem(word: str) -> str:
    if len(word) >= 4 and word.endswith("y"):
        word = word[:-1] + "i"
    if len(word) >= 4 and word.endswith("e"):
        word = word[:-1]
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokens(text: str) -> set[str]:
    spaced = CAMEL_BOUNDARY.sub(" ", text)
    return {
        stem(w)
        for w in re.findall(r"[a-z0-9]+", spaced.lower())
        if w not in STOP_WORDS
    }


def load_triggers(root: Path = ROOT) -> dict[str, set[str]]:
    triggers: dict[str, set[str]] = {}
    for area in AREAS:
        for skill_md in sorted((root / area).glob("*/SKILL.md")):
            fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            if fm and fm.get("name"):
                triggers[fm["name"]] = tokens(trigger_text(fm.get("description", "")))
    return triggers


@dataclass(frozen=True)
class RouteResult:
    outcome: Literal["route", "no_match", "tie"]
    skill: str | None = None


def route_result(prompt: str, triggers: dict[str, set[str]]) -> RouteResult:
    """Return the best route and distinguish ties from prompts with no overlap."""
    words = tokens(prompt)
    scores = {slug: len(words & t) for slug, t in triggers.items()}
    best = max(scores.values(), default=0)
    if best == 0:
        return RouteResult("no_match")
    winners = [slug for slug, score in scores.items() if score == best]
    if len(winners) != 1:
        return RouteResult("tie")
    return RouteResult("route", winners[0])


def route(prompt: str, triggers: dict[str, set[str]]) -> str | None:
    """Return the unique best-matching slug, preserving the original interface."""
    result = route_result(prompt, triggers)
    return result.skill if result.outcome == "route" else None


def format_result(result: RouteResult) -> str:
    return f"route:{result.skill}" if result.outcome == "route" else result.outcome


def run(cases_path: Path, triggers: dict[str, set[str]]) -> list[str]:
    failures: list[str] = []
    category_counts = {category: 0 for category in sorted(CASE_CATEGORIES)}
    outcome_counts = {outcome: 0 for outcome in sorted(OUTCOMES)}
    covered_areas: set[str] = set()
    row_count = 0

    with cases_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required_fields = {
            "category",
            "prompt",
            "expected_outcome",
            "expected_route",
        }
        missing_fields = required_fields - set(reader.fieldnames or ())
        if missing_fields:
            failures.append(f"CSV missing required column(s): {', '.join(sorted(missing_fields))}")
            print(f"FAIL: {failures[-1]}")
            return failures

        for row_number, row in enumerate(reader, 2):
            row_count += 1
            category = row["category"]
            prompt = row["prompt"]
            expected_outcome = row["expected_outcome"]
            expected_route = row["expected_route"]

            problems = []
            if category not in CASE_CATEGORIES:
                problems.append(f"unknown category {category!r}")
            else:
                category_counts[category] += 1
            if expected_outcome not in OUTCOMES:
                problems.append(f"unknown expected outcome {expected_outcome!r}")
            else:
                outcome_counts[expected_outcome] += 1
            if expected_outcome == "route":
                if not expected_route:
                    problems.append("route outcome requires expected_route")
                elif expected_route not in triggers:
                    problems.append(f"unknown expected skill {expected_route!r}")
            elif expected_route:
                problems.append("no_match and tie outcomes must have an empty expected_route")

            actual = route_result(prompt, triggers)
            passed = (
                not problems
                and actual.outcome == expected_outcome
                and actual.skill == (expected_route or None)
            )
            if passed:
                if actual.skill:
                    for area in AREAS:
                        if actual.skill.startswith(f"{area.removesuffix('-skills')}-"):
                            covered_areas.add(area)
                            break
                print(
                    f"PASS [{category}] row {row_number}: {prompt!r} "
                    f"=> {format_result(actual)}"
                )
            else:
                details = "; ".join(problems) if problems else (
                    f"expected {expected_outcome}"
                    f"{':' + expected_route if expected_route else ''}, "
                    f"got {format_result(actual)}"
                )
                failure = f"row {row_number} [{category}]: {details}"
                failures.append(failure)
                print(f"FAIL [{category}] {failure}")

    if row_count == 0:
        failures.append("cases CSV contains no assertions")
        print(f"FAIL: {failures[-1]}")

    for category in sorted(CASE_CATEGORIES):
        passed = category_counts[category] > 0
        message = f"case category '{category}' has {category_counts[category]} assertion(s)"
        print(f"{'PASS' if passed else 'FAIL'}: coverage: {message}")
        if not passed:
            failures.append(message)

    loaded_areas = {
        area
        for area in AREAS
        if any(slug.startswith(f"{area.removesuffix('-skills')}-") for slug in triggers)
    }
    for area in AREAS:
        passed = area in covered_areas and area in loaded_areas
        message = (
            f"{area} has a passing skill-route assertion"
            if passed
            else f"{area} has no passing skill-route assertion"
        )
        print(f"{'PASS' if passed else 'FAIL'}: coverage: {message}")
        if not passed:
            failures.append(message)

    print(
        f"Coverage: {row_count} case(s), {len(triggers)} skill trigger(s) "
        f"across {len(loaded_areas)}/{len(AREAS)} subject areas; "
        f"outcomes: {', '.join(f'{key}={value}' for key, value in outcome_counts.items())}."
    )
    print(
        "Coverage limitations: hand-curated prompts and stemmed lexical overlap "
        "do not measure semantic understanding, prompt distribution, or real-world routing quality."
    )
    return failures


def main(argv: list[str]) -> int:
    cases = Path(argv[0]) if argv else DEFAULT_CASES
    failures = run(cases, load_triggers())
    if failures:
        print(f"FAIL: {len(failures)} trigger assertion(s) or coverage check(s) failed")
        return 1
    print("PASS: all trigger assertions and coverage checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
