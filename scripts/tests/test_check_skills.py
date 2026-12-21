import csv
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from scripts import check_skills, check_triggers, install_skills


def skill_text(name: str, description: str, dependency: str = "") -> str:
    dependency_line = f"Depends-on: {dependency}\n" if dependency else ""
    lines = [
        "---",
        f"name: {name}",
        f"description: {description}",
        dependency_line.rstrip("\n"),
        "---",
        "",
        f"# {name}",
        "",
        "## Scope",
        "Fixture scope.",
        "",
        "## Workflow",
        "1. Apply the fixture.",
        "",
        "## Rules",
        "- Keep the fixture deterministic.",
        "",
        "## Done when",
        "- The fixture passes.",
    ]
    while len(lines) < 60:
        lines.append("<!-- fixture padding -->")
    return "\n".join(lines) + "\n"


class CheckTriggersRouteTests(unittest.TestCase):
    def test_stem_matches_verb_and_noun_forms(self) -> None:
        self.assertEqual(check_triggers.stem("schedule"), check_triggers.stem("scheduling"))
        self.assertEqual(check_triggers.stem("retry"), check_triggers.stem("retries"))

    def test_camel_case_identifiers_split_into_words(self) -> None:
        words = check_triggers.tokens("ProcessPoolExecutor")
        expected = {check_triggers.stem(w) for w in ("process", "pool", "executor")}
        self.assertTrue(expected <= words)

    def test_unique_best_match_routes_to_that_skill(self) -> None:
        triggers = {
            "alpha-skill": check_triggers.tokens("Use when parsing YAML config files"),
            "beta-skill": check_triggers.tokens("Use when scheduling nightly jobs"),
        }
        self.assertEqual(check_triggers.route("schedule the nightly job", triggers), "beta-skill")

    def test_tied_best_match_is_not_routed(self) -> None:
        triggers = {
            "alpha-skill": check_triggers.tokens("Use when testing functions"),
            "beta-skill": check_triggers.tokens("Use when testing classes"),
        }
        self.assertIsNone(check_triggers.route("testing", triggers))
        result = check_triggers.route_result("testing", triggers)
        self.assertEqual(result.outcome, "tie")
        self.assertIsNone(result.skill)

    def test_no_match_is_distinct_from_a_tied_route(self) -> None:
        triggers = {
            "alpha-skill": check_triggers.tokens("Use when parsing YAML config files"),
            "beta-skill": check_triggers.tokens("Use when scheduling nightly jobs"),
        }
        result = check_triggers.route_result("recommend a lentil recipe", triggers)
        self.assertEqual(result.outcome, "no_match")
        self.assertIsNone(result.skill)


class TriggerSuiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_repository_cases_cover_outcomes_and_all_subject_areas(self) -> None:
        with check_triggers.DEFAULT_CASES.open(newline="", encoding="utf-8") as handle:
            cases = list(csv.DictReader(handle))

        self.assertEqual(
            {"route", "no_match", "tie"},
            {case["expected_outcome"] for case in cases},
        )
        routed_slugs = {
            case["expected_route"]
            for case in cases
            if case["expected_outcome"] == "route"
        }
        covered_areas = {
            area
            for area in check_triggers.AREAS
            if any(
                slug.startswith(f"{area.removesuffix('-skills')}-")
                for slug in routed_slugs
            )
        }
        self.assertEqual(set(check_triggers.AREAS), covered_areas)

        with redirect_stdout(StringIO()):
            failures = check_triggers.run(
                check_triggers.DEFAULT_CASES,
                check_triggers.load_triggers(),
            )
        self.assertEqual([], failures)

    def test_expected_outcome_mismatch_fails_suite(self) -> None:
        cases_path = self.root / "cases.csv"
        with cases_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                ["category", "prompt", "expected_outcome", "expected_route"]
            )
            writer.writerow(["positive", "parse YAML config files", "no_match", ""])

        triggers = {
            "alpha-skill": check_triggers.tokens("Use when parsing YAML config files")
        }
        output = StringIO()
        with patch.object(check_triggers, "load_triggers", return_value=triggers):
            with redirect_stdout(output):
                exit_code = check_triggers.main([str(cases_path)])

        self.assertEqual(1, exit_code)
        self.assertIn("expected no_match, got route:alpha-skill", output.getvalue())


class DependencyClosureTests(unittest.TestCase):
    @staticmethod
    def flat(**deps: str) -> dict[str, tuple[str, dict]]:
        """Build a flat catalog. Each value is 'area:dep;dep' or 'area:' (no deps)."""
        catalog = {}
        for slug, spec in deps.items():
            subject, _, dependency_list = spec.partition(":")
            catalog[slug] = (subject, {"Depends-on": dependency_list.replace(",", ";")})
        return catalog

    def test_transitive_prerequisites_are_added_with_parent_chain(self) -> None:
        flat = self.flat(top="py:mid", mid="py:leaf", leaf="py:")
        plan, added = install_skills.dependency_closure(["top"], flat)
        self.assertEqual(plan, ["top", "mid", "leaf"])
        self.assertEqual(added["leaf"], "dep of mid <- top")

    def test_cross_area_dependency_is_not_followed(self) -> None:
        flat = self.flat(top="py:other-area-skill", **{"other-area-skill": "c:"})
        plan, _ = install_skills.dependency_closure(["top"], flat)
        self.assertEqual(plan, ["top"])

    def test_see_reference_in_description_is_not_followed(self) -> None:
        flat = {
            "top": ("py", {"Depends-on": "", "Brief description": "Not for x (see sibling)"}),
            "sibling": ("py", {"Depends-on": ""}),
        }
        plan, added = install_skills.dependency_closure(["top"], flat)
        self.assertEqual(plan, ["top"])
        self.assertEqual(added, {})


class CheckSkillsSemanticTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.area = self.root / "probe-skills"
        self.area.mkdir()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_area(
        self,
        dependency: str = "",
        frontmatter_dependency: str = "",
        description: str | None = None,
        taxonomy_description: str | None = None,
    ) -> None:
        description = description or (
            "Use when testing fixtures. Covers semantic checks. "
            "Not for base behavior (see probe-base)."
        )
        taxonomy_description = taxonomy_description or description
        rows = [
            ["Fixture", "Base", "probe-base", "ready", "", description],
            [
                "Fixture",
                "Child",
                "probe-child",
                "ready",
                dependency,
                taxonomy_description,
            ],
        ]
        with (self.area / "taxonomy.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                ["Classification", "Skill", "Slug", "Status", "Depends-on", "Brief description"]
            )
            writer.writerows(rows)
        (self.area / "probe-base").mkdir(exist_ok=True)
        (self.area / "probe-child").mkdir(exist_ok=True)
        (self.area / "probe-base" / "SKILL.md").write_text(
            skill_text("probe-base", description)
        )
        (self.area / "probe-child" / "SKILL.md").write_text(
            skill_text("probe-child", description, frontmatter_dependency)
        )

    def test_matching_frontmatter_and_taxonomy_dependencies_pass(self) -> None:
        self.write_area(
            dependency="probe-base",
            frontmatter_dependency="probe-base",
        )
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertEqual([], errors)

    def test_bundled_references_are_checked_in_skill_context(self) -> None:
        self.write_area()
        skill = self.area / "probe-base"
        (skill / "references").mkdir()
        (skill / "references" / "Guide.md").write_text("guide")
        (skill / "scripts").mkdir()
        (skill / "scripts" / "run.sh").write_text("script")
        path = skill / "SKILL.md"
        path.write_text(path.read_text() + (
            "\n[guide](references/Guide.md#intro) and `./scripts/run.sh`.\n"
            "`references/Missing.md` and [wrong](references/guide.md).\n"
            "`scripts/project-script.sh`, `./bootstrap`, and [external](https://example.com/doc).\n"
            "```markdown\n[example](../project/example.md)\n```\n"
        ))
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertEqual(2, len(errors), errors)
        self.assertTrue(any("references/Missing.md" in error for error in errors), errors)
        self.assertTrue(any("references/guide.md" in error and "case" in error
                            for error in errors), errors)

    def test_reference_must_be_contained_and_published(self) -> None:
        self.write_area()
        skill = self.area / "probe-base"
        (skill / ".private").mkdir()
        (skill / ".private" / "notes.md").write_text("not published")
        path = skill / "SKILL.md"
        path.write_text(path.read_text() + (
            "\n[private](.private/notes.md) and [outside](../other.md).\n"
        ))
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(any(".private/notes.md" in error and "catalog" in error
                            for error in errors), errors)
        self.assertTrue(any("../other.md" in error and "skill directory" in error
                            for error in errors), errors)

    def test_generic_not_for_owner_is_rejected_in_frontmatter_and_taxonomy(self) -> None:
        generic = (
            "Use when testing fixtures. Covers semantic checks. "
            "Not for ownership details (see the matching tool skill)."
        )
        self.write_area(description=generic, taxonomy_description=generic)
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        generic_errors = [error for error in errors if "generic owner phrase" in error]
        self.assertGreaterEqual(len(generic_errors), 2)

    def test_orphan_skill_directory_with_dependency_is_reported_not_crash(self) -> None:
        self.write_area(dependency="probe-base", frontmatter_dependency="probe-base")
        orphan = self.area / "probe-orphan"
        orphan.mkdir()
        (orphan / "SKILL.md").write_text(
            skill_text("probe-orphan", (
                "Use when testing fixtures. Covers semantic checks. "
                "Not for base behavior (see probe-base)."
            ), dependency="probe-base")
        )
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("probe-orphan: no row in taxonomy.csv" in error for error in errors),
            errors,
        )

    def test_plural_generic_not_for_owner_is_rejected(self) -> None:
        generic = (
            "Use when testing fixtures. Covers semantic checks. "
            "Not for ownership details (see the relevant skills)."
        )
        self.write_area(description=generic, taxonomy_description=generic)
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        generic_errors = [error for error in errors if "generic owner phrase" in error]
        self.assertGreaterEqual(len(generic_errors), 2)

    def test_frontmatter_dependency_must_match_taxonomy(self) -> None:
        self.write_area(
            dependency="probe-base",
            frontmatter_dependency="probe-child",
        )
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("does not match taxonomy.csv" in error for error in errors),
            errors,
        )

    def test_missing_required_heading_is_rejected(self) -> None:
        self.write_area()
        path = self.area / "probe-base" / "SKILL.md"
        path.write_text(path.read_text().replace("## Rules", "## Guidelines"))
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("missing required heading '## Rules'" in error for error in errors),
            errors,
        )

    def test_overlong_description_is_rejected(self) -> None:
        long_description = "Use when testing. Covers " + "x" * 600 + ". Not for base (see probe-base)."
        self.write_area(description=long_description)
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("limit 600" in error for error in errors),
            errors,
        )

    def test_description_with_yaml_mapping_separator_must_be_quoted(self) -> None:
        description = (
            "Use when testing fixtures: now. Covers semantic checks. "
            "Not for base behavior (see probe-base)."
        )
        self.write_area(description=description)
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(any("quote description" in error for error in errors), errors)
        for path in self.area.glob("*/SKILL.md"):
            path.write_text(path.read_text().replace(
                f"description: {description}", f'description: "{description}"'
            ))
        errors = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertEqual([], errors)

    def test_invalid_portable_skill_name_is_rejected(self) -> None:
        self.write_area()
        (self.area / "probe-base").rename(self.area / "probe--base")
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(any("skill name must be" in error for error in errors), errors)

    def test_unknown_taxonomy_status_is_rejected(self) -> None:
        self.write_area()
        taxonomy = self.area / "taxonomy.csv"
        taxonomy.write_text(taxonomy.read_text().replace(",ready,", ",shipped,", 1))
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("unknown status 'shipped'" in error for error in errors),
            errors,
        )

    def test_stale_taxonomy_brief_is_rejected(self) -> None:
        self.write_area(taxonomy_description="An outdated brief.")
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertTrue(
            any("Brief description is stale" in error for error in errors),
            errors,
        )

    def test_sync_rewrites_stale_brief_from_frontmatter(self) -> None:
        self.write_area(taxonomy_description="An outdated brief.")
        changed = check_skills.sync_briefs(self.area)
        self.assertEqual(changed, ["probe-child"])
        errors: list[str] = []
        check_skills.check_area(self.area, errors, root=self.root)
        self.assertEqual(errors, [])


    def test_duplicate_description_is_rejected(self) -> None:
        self.write_area()
        errors: list[str] = []
        check_skills.check_unique_descriptions([self.area], errors, root=self.root)
        self.assertTrue(
            any("duplicate description" in error for error in errors),
            errors,
        )

    def test_readme_count_mismatch_is_rejected(self) -> None:
        self.write_area()
        readme = self.area.parent / "README.md"
        readme.write_text("- `probe-skills/` — probe (5 skills, see x)\n", encoding="utf-8")
        errors: list[str] = []
        check_skills.check_readme_counts([self.area], errors, readme=readme)
        self.assertTrue(any("README says 5 skills" in e for e in errors), errors)

    def test_not_for_pointing_to_unknown_slug_is_rejected(self) -> None:
        self.write_area(
            description="Use when x. Covers y. Not for z (see probe-missing).",
        )
        errors: list[str] = []
        check_skills.check_not_for_targets([self.area], errors)
        self.assertTrue(any("unknown slug 'probe-missing'" in e for e in errors), errors)

    def write_short_skill(self, slug: str, marked: bool, listed: bool = True) -> Path:
        area = self.root / f"{slug.split('-')[0]}-skills"
        area.mkdir(exist_ok=True)
        description = "Use when orchestrating fixtures."
        with (area / "taxonomy.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(
                ["Classification", "Skill", "Slug", "Status", "Depends-on", "Brief description"]
            )
            if listed:
                writer.writerow(["Fixture", "Orchestrator", slug, "ready", "", description])
        skill_dir = area / slug
        skill_dir.mkdir()
        text = skill_text(slug, description).replace("<!-- fixture padding -->\n", "")
        if marked:
            text = text.replace("---\n\n#", "---\n\n<!-- skill-type: orchestrator -->\n\n#", 1)
        (skill_dir / "SKILL.md").write_text(text)
        return area

    def test_added_and_renamed_orchestrators_are_detected_by_marker(self) -> None:
        old_slug, new_slug = "probe-new-orchestrator", "probe-renamed-orchestrator"
        area = self.write_short_skill(old_slug, marked=True)
        errors: list[str] = []
        check_skills.check_area(area, errors, root=self.root)
        self.assertEqual([], errors)

        (area / old_slug).rename(area / new_slug)
        for path in (area / "taxonomy.csv", area / new_slug / "SKILL.md"):
            path.write_text(path.read_text().replace(old_slug, new_slug))
        check_skills.check_area(area, errors, root=self.root)
        self.assertEqual([], errors)

    def test_unmarked_former_orchestrator_gets_normal_checks(self) -> None:
        area = self.write_short_skill("python-new-project", marked=False)
        errors: list[str] = []
        check_skills.check_area(area, errors, root=self.root)
        self.assertTrue(any("lines, expected 60-120" in error for error in errors), errors)
        self.assertTrue(any("description missing '. Covers' clause" in error for error in errors), errors)

    def test_marked_orchestrator_missing_from_taxonomy_is_rejected(self) -> None:
        area = self.write_short_skill("probe-missing", marked=True, listed=False)
        errors: list[str] = []
        check_skills.check_area(area, errors, root=self.root)
        self.assertTrue(any("probe-missing: no row in taxonomy.csv" in error for error in errors), errors)

    def test_normal_skill_length_boundaries_are_unchanged(self) -> None:
        self.write_area()
        path = self.area / "probe-base" / "SKILL.md"
        original = path.read_text().splitlines()
        for length in (59, 60, 120, 121):
            with self.subTest(length=length):
                lines = (original + ["<!-- fixture padding -->"] * 61)[:length]
                path.write_text("\n".join(lines) + "\n")
                errors: list[str] = []
                check_skills.check_area(self.area, errors, root=self.root)
                length_errors = [error for error in errors if "lines, expected 60-120" in error]
                self.assertEqual(bool(length_errors), length in (59, 121), errors)


if __name__ == "__main__":
    unittest.main()
