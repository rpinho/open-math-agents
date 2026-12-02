#!/usr/bin/env python3
"""Check that lint diagnostics survive being written as a checker verdict."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CHECKER = Path(__file__).resolve().parents[1] / "tools" / "check.sh"


class LintDiagnosticsTest(unittest.TestCase):
    def test_rejection_preserves_diagnostics(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            tools = root / "tools"
            tools.mkdir()
            shutil.copy2(CHECKER, tools / "check.sh")
            (tools / "lint.py").write_text(
                "from pathlib import Path\n"
                "import sys\n"
                "sys.stdout.write(Path('lint.json').read_text(encoding='utf-8'))\n"
                "sys.exit(1)\n",
                encoding="utf-8",
            )

            for count in (1, 22_000):
                with self.subTest(diagnostics=count):
                    errors = [
                        "set_option unknown 0 not allowed (only numeric "
                        "maxHeartbeats/maxRecDepth/synthInstance.* with `in`)"
                    ] * count
                    lint = {"ok": False, "file": "proofs/fixture.lean", "errors": errors}
                    (root / "lint.json").write_text(json.dumps(lint), encoding="utf-8")
                    output = root / f"verdict-{count}.json"
                    result = subprocess.run(
                        ["bash", "tools/check.sh", lint["file"], output.name],
                        cwd=root, capture_output=True, text=True, timeout=20,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(
                        json.loads(output.read_text(encoding="utf-8")),
                        dict(lint, verdict="rejected", reason="lint: " + "; ".join(errors), log=""),
                    )


if __name__ == "__main__":
    unittest.main()
