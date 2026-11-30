import csv
import tempfile
import unittest
from pathlib import Path

from scripts import check_skills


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


if __name__ == "__main__":
    unittest.main()
