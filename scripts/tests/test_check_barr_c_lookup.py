import subprocess
import sys
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
LOOKUP = ROOT / "c-skills/c-code-review-barr/references/barr-c-2018.yaml"


class BarrCLookupTests(unittest.TestCase):
    def test_validator_passes_lookup(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts/check_barr_c_lookup.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)

    def test_lookup_is_edition_pinned_and_unique(self) -> None:
        catalog = yaml.safe_load(LOOKUP.read_text(encoding="utf-8"))
        self.assertEqual(catalog["edition"], "BARR-C:2018")

        ids = [rule["id"] for rule in catalog["rules"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 150)

    def test_representative_rule_entries_exist(self) -> None:
        catalog = yaml.safe_load(LOOKUP.read_text(encoding="utf-8"))
        by_id = {rule["id"]: rule for rule in catalog["rules"]}
        for rule_id in (
            "1.3.a",
            "1.8.c",
            "5.2.a",
            "5.3.c",
            "6.5.b",
            "7.2.a",
            "8.3.b",
        ):
            self.assertIn(rule_id, by_id)


if __name__ == "__main__":
    unittest.main()
