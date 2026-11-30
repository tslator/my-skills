"""Route trigger prompts to skills by lexical overlap with each trigger.

Usage: python3 -m scripts.check_triggers [CASES_CSV]

Each row of the cases CSV has `prompt` and `expected` (a skill slug). A prompt
routes to the skill whose description (minus its ``Not for`` exclusions) shares
the most stemmed content words with it. Ties and misses count as failures.
"""

import csv
import re
import sys
from pathlib import Path

from scripts.check_skills import ROOT, parse_frontmatter

DEFAULT_CASES = ROOT / "scripts" / "trigger_cases.csv"
AREAS = ("python-skills", "fleet-skills")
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


def route(prompt: str, triggers: dict[str, set[str]]) -> str | None:
    """Return the best-matching slug, or None when the best score is tied or zero."""
    words = tokens(prompt)
    scores = {slug: len(words & t) for slug, t in triggers.items()}
    best = max(scores.values(), default=0)
    if best == 0:
        return None
    winners = [slug for slug, score in scores.items() if score == best]
    return winners[0] if len(winners) == 1 else None


def run(cases_path: Path, triggers: dict[str, set[str]]) -> list[str]:
    failures: list[str] = []
    with cases_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            got = route(row["prompt"], triggers)
            if got != row["expected"]:
                failures.append(
                    f"{row['prompt']!r}: expected {row['expected']}, got {got or 'no unique match'}"
                )
    return failures


def main(argv: list[str]) -> int:
    cases = Path(argv[0]) if argv else DEFAULT_CASES
    failures = run(cases, load_triggers())
    for failure in failures:
        print(f"  - {failure}")
    if failures:
        print(f"FAIL: {len(failures)} trigger case(s) misrouted")
        return 1
    print("OK: all trigger cases routed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
