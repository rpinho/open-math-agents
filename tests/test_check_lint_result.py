#!/usr/bin/env python3
"""Check what the checker reports when lint cannot load its catalog."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class LintResultTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        for directory in ("data", "proofs", "tools"):
            (self.root / directory).mkdir()
        for script in ("check.sh", "lint.py"):
            shutil.copy2(ROOT / "tools" / script, self.root / "tools" / script)
        (self.root / "proofs/sample.lean").touch()
        self.catalog = self.root / "data/catalog.json"

    def check_candidate(self, candidate, status):
        result = subprocess.run(
            ["bash", "tools/check.sh", candidate, "verdict.json"],
            cwd=self.root, capture_output=True, text=True, timeout=20,
        )
        output = (self.root / "verdict.json").read_text(encoding="utf-8")
        self.assertEqual(result.returncode, status, output or result.stderr)
        verdict = json.loads(output)
        self.assertEqual(verdict["file"], candidate)
        return verdict

    def test_no_lint_result_is_a_checker_fault(self):
        for contents in (None, "{"):
            with self.subTest(catalog=contents):
                if contents is not None:
                    self.catalog.write_text(contents, encoding="utf-8")
                verdict = self.check_candidate("proofs/sample.lean", 2)
                self.assertEqual(verdict["verdict"], "fault")
                self.assertEqual(verdict["reason"], "lint produced no result (exit 1)")

    def test_a_lint_rejection_is_still_a_rejection(self):
        self.catalog.write_text('{"problems": []}', encoding="utf-8")
        verdict = self.check_candidate("sample.txt", 1)
        self.assertEqual(verdict["verdict"], "rejected")
        self.assertIn("file must be proofs/", verdict["reason"])


if __name__ == "__main__":
    unittest.main()
