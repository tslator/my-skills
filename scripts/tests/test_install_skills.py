import json
import os
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from scripts import check_skills, install_skills


ROOT = Path(__file__).resolve().parents[2]
INSTALLER = ROOT / "scripts" / "install_skills.py"


class InstallerTargetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.project = self.root / "project"
        self.home.mkdir()
        self.project.mkdir()
        self.env = os.environ.copy()
        self.env["HOME"] = str(self.home)
        self.env["XDG_CONFIG_HOME"] = str(self.root / "xdg")

    def run_installer(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(INSTALLER), *args],
            cwd=self.project, env=self.env, text=True, capture_output=True,
        )

    def test_scope_conflicts_are_rejected_in_any_position(self) -> None:
        for target in ("opencode", "copilot"):
            for args in (
                ("--global", "--project", str(self.project), "status"),
                ("--global", "status", "--project", str(self.project)),
                ("--project", str(self.project), "status", "--global"),
                ("status", "--global", "--project", str(self.project)),
            ):
                with self.subTest(target=target, args=args):
                    result = self.run_installer("--target", target, *args)
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn("--global", result.stderr)
                    self.assertIn("--project", result.stderr)
        self.assertEqual([], list(self.project.iterdir()))
        self.assertEqual([], list(self.home.iterdir()))

    def test_resolved_paths_for_project_and_global(self) -> None:
        project = self.run_installer("--target", "copilot", "--resolve-paths")
        self.assertEqual(0, project.returncode, project.stderr)
        self.assertIn(str(self.project / ".github" / "skills"), project.stdout)
        global_ = self.run_installer(
            "--target", "copilot", "--global", "--home", str(self.home),
            "--resolve-paths",
        )
        self.assertEqual(0, global_.returncode, global_.stderr)
        self.assertIn(str(self.home / ".copilot" / "skills"), global_.stdout)
        self.assertNotIn(str(self.root / "xdg"), global_.stdout)

    def test_install_status_drift_and_uninstall_preserve_foreign_skill(self) -> None:
        root = self.project / ".github" / "skills"
        foreign = root / "foreign-skill"
        foreign.mkdir(parents=True)
        (foreign / "SKILL.md").write_text("foreign")
        install = self.run_installer(
            "install", "python-error-handling", "--target", "copilot",
        )
        self.assertEqual(0, install.returncode, install.stderr)
        skill = root / "python-error-handling" / "SKILL.md"
        self.assertTrue(skill.is_file())
        status = self.run_installer("status", "--target", "copilot")
        self.assertEqual(0, status.returncode, status.stderr)
        self.assertIn("up-to-date python-error-handling", status.stdout)
        (skill.parent / "local-note.txt").write_text("local")
        update = self.run_installer("update", "--target", "copilot")
        self.assertNotEqual(0, update.returncode)
        self.assertIn("drifted", update.stderr)
        self.assertTrue((skill.parent / "local-note.txt").exists())
        reinstall = self.run_installer(
            "install", "python-error-handling", "--target", "copilot",
        )
        self.assertNotEqual(0, reinstall.returncode)
        self.assertIn("locally modified", reinstall.stderr)
        update = self.run_installer("update", "--target", "copilot", "--force")
        self.assertEqual(0, update.returncode, update.stderr)
        self.assertFalse((skill.parent / "local-note.txt").exists())
        uninstall = self.run_installer(
            "uninstall", "--all", "--target", "copilot",
        )
        self.assertEqual(0, uninstall.returncode, uninstall.stderr)
        self.assertFalse(skill.exists())
        self.assertEqual("foreign", (foreign / "SKILL.md").read_text())

    def test_selected_foreign_conflict_requires_force_without_adopting_others(self) -> None:
        root = self.project / ".github" / "skills"
        for slug in ("python-error-handling", "unrelated"):
            directory = root / slug
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text("foreign")
        args = ("install", "python-error-handling", "--target", "copilot")
        result = self.run_installer(*args)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual("foreign", (root / "python-error-handling" / "SKILL.md").read_text())
        result = self.run_installer(*args, "--force")
        self.assertEqual(0, result.returncode, result.stderr)
        result = self.run_installer("uninstall", "--all", "--target", "copilot")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("foreign", (root / "unrelated" / "SKILL.md").read_text())

    def test_global_install_uses_requested_home(self) -> None:
        result = self.run_installer(
            "install", "python-error-handling", "--target", "copilot",
            "--global", "--home", str(self.home),
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(
            (self.home / ".copilot" / "skills" / "python-error-handling" / "SKILL.md").is_file()
        )
        self.assertFalse((self.project / ".github").exists())

    def test_dependency_selection_and_bundled_resources(self) -> None:
        result = self.run_installer(
            "install", "python-new-project", "fleet-bead-pilot",
            "--with-deps", "--target", "copilot",
        )
        self.assertEqual(0, result.returncode, result.stderr)
        root = self.project / ".github" / "skills"
        self.assertTrue((root / "python-project-setup" / "SKILL.md").is_file())
        self.assertTrue(
            (root / "fleet-bead-pilot" / "references" / "gate-templates.md").is_file()
        )

    def test_bundled_references_survive_project_installs_for_both_targets(self) -> None:
        for target, target_dir in (("copilot", ".github"), ("opencode", ".opencode")):
            with self.subTest(target=target):
                result = self.run_installer("install", "fleet-bead-pilot", "--target", target)
                self.assertEqual(0, result.returncode, result.stderr)
                skill = self.project / target_dir / "skills" / "fleet-bead-pilot" / "SKILL.md"
                errors: list[str] = []
                check_skills.check_skill_resources(skill, skill.read_text(), errors, self.project)
                self.assertEqual([], errors)
                (skill.parent / "references" / "worker-prompt.md").unlink()
                check_skills.check_skill_resources(skill, skill.read_text(), errors, self.project)
                self.assertTrue(any("worker-prompt.md" in error for error in errors), errors)

    def test_catalog_publishes_referenced_files_and_rejects_excluded_reference(self) -> None:
        skill = self.root / "probe-skills" / "probe-bundle"
        (skill / "references").mkdir(parents=True)
        (skill / "references" / "guide.md").write_text("guide")
        (skill / ".private").mkdir()
        (skill / ".private" / "secret.md").write_text("not published")
        path = skill / "SKILL.md"
        path.write_text("[guide](references/guide.md)\n")
        catalog = {"probe": {"probe-bundle": {"Status": "ready"}}}
        with patch.object(install_skills, "ROOT", self.root):
            with redirect_stdout(StringIO()):
                result = install_skills.cmd_catalog(
                    Namespace(out="catalog", subject="probe"), catalog
                )
        self.assertEqual(0, result)
        out = self.root / "catalog"
        entries = json.loads((out / "index.json").read_text())["skills"]
        self.assertIn("references/guide.md", entries[0]["files"])
        self.assertNotIn(".private/secret.md", entries[0]["files"])
        published_skill = out / "probe-bundle" / "SKILL.md"
        self.assertEqual("guide", (published_skill.parent / "references" / "guide.md").read_text())
        errors: list[str] = []
        check_skills.check_skill_resources(path, path.read_text(), errors, self.root)
        self.assertEqual([], errors)
        check_skills.check_skill_resources(
            published_skill, published_skill.read_text(), errors, self.root
        )
        self.assertEqual([], errors)
        path.write_text(path.read_text() + "[hidden](.private/secret.md)\n")
        check_skills.check_skill_resources(path, path.read_text(), errors, self.root)
        self.assertTrue(any(".private/secret.md" in error and "catalog" in error
                            for error in errors), errors)

    def test_opencode_install_still_uses_its_own_project_location(self) -> None:
        result = self.run_installer("install", "python-error-handling")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(
            (self.project / ".opencode" / "skills" / "python-error-handling" / "SKILL.md").is_file()
        )
        self.assertFalse((self.project / ".github").exists())

    def test_added_source_file_is_outdated(self) -> None:
        source = self.root / "source"
        destination = self.root / "skills" / "example"
        source.mkdir()
        destination.mkdir(parents=True)
        (source / "SKILL.md").write_text("skill")
        (destination / "SKILL.md").write_text("skill")
        lock = {"example": {"source": "source", "files": install_skills.hash_tree(destination)}}
        (source / "new-reference.md").write_text("new")
        with patch.object(install_skills, "ROOT", self.root):
            report = install_skills.classify(lock, destination.parent)
        self.assertEqual("outdated", report["example"][0])

    def test_selected_symlink_is_not_followed_even_with_force(self) -> None:
        root = self.project / ".github" / "skills"
        root.mkdir(parents=True)
        foreign = self.root / "foreign"
        foreign.mkdir()
        (foreign / "SKILL.md").write_text("foreign")
        (root / "python-error-handling").symlink_to(foreign, target_is_directory=True)
        result = self.run_installer(
            "install", "python-error-handling", "--target", "copilot", "--force",
        )
        self.assertNotEqual(0, result.returncode)
        self.assertEqual("foreign", (foreign / "SKILL.md").read_text())

    def test_update_and_uninstall_refuse_replaced_managed_symlink(self) -> None:
        result = self.run_installer(
            "install", "python-error-handling", "--target", "copilot",
        )
        self.assertEqual(0, result.returncode, result.stderr)
        root = self.project / ".github" / "skills"
        skill = root / "python-error-handling"
        skill.rename(root / "original")
        foreign = self.root / "foreign"
        foreign.mkdir()
        (foreign / "SKILL.md").write_text("foreign")
        skill.symlink_to(foreign, target_is_directory=True)
        for args in (("update", "--force"), ("uninstall", "--all")):
            with self.subTest(args=args):
                result = self.run_installer("--target", "copilot", *args)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("symlinks", result.stderr)
                self.assertEqual("foreign", (foreign / "SKILL.md").read_text())

    def test_force_replaces_directory_without_following_nested_symlinks(self) -> None:
        skill = self.project / ".github" / "skills" / "python-error-handling"
        skill.mkdir(parents=True)
        foreign = self.root / "foreign.md"
        foreign.write_text("foreign")
        (skill / "SKILL.md").symlink_to(foreign)
        result = self.run_installer(
            "install", "python-error-handling", "--target", "copilot", "--force",
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertFalse((skill / "SKILL.md").is_symlink())
        self.assertEqual("foreign", foreign.read_text())

    def test_opencode_only_operations_are_rejected_for_copilot(self) -> None:
        for args in (
            ("enable",), ("disable",), ("gate",), ("catalog",),
            ("install", "python-error-handling", "--agent"),
            ("--config", str(self.root / "config.json"), "status"),
        ):
            with self.subTest(args=args):
                result = self.run_installer("--target", "copilot", *args)
                self.assertNotEqual(0, result.returncode)
                self.assertIn("copilot", result.stderr)
        self.assertEqual([], list(self.project.iterdir()))


if __name__ == "__main__":
    unittest.main()
