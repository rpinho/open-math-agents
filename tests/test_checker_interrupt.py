import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check.sh"


class CheckerInterruptTest(unittest.TestCase):
    def test_compiler_exit_classification(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "tools"
            tools.mkdir()
            shutil.copyfile(CHECK, tools / "check.sh")
            (tools / "lint.py").write_text(
                'print(\'{"imports":"Mathlib","theorem":"OMA.solution","type":"proof"}\')\n'
            )
            (root / "data").mkdir()
            fc = root / "fc"
            subprocess.run(["git", "init", "-q", "--template=", str(fc)], check=True)
            subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                 "commit", "-qm", "fixture", "--allow-empty", "--no-gpg-sign"], cwd=fc, check=True,
            )
            pin = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=fc, text=True).strip()
            (root / "data" / "catalog.json").write_text(json.dumps({"meta": {"upstreamCommit": pin}}))
            (root / "proofs").mkdir()
            (root / "proofs" / "sample.lean").write_text("-- Synthetic checker input\n")

            (tools / "timeout").write_text(
                '#!/bin/bash\n'
                '[[ "$COMPILER_OUTCOME" != timeout ]] || exit 124\n'
                'shift\n'
                'exec "$@"\n'
            )
            (tools / "lake").write_text(
                '#!/bin/bash\n'
                'echo "synthetic compiler diagnostic" >&2\n'
                '[[ "$COMPILER_OUTCOME" != error ]] || exit 1\n'
                'kill -s "$COMPILER_OUTCOME" "$$"\n'
            )
            for name in ("timeout", "lake"):
                (tools / name).chmod(0o755)

            for outcome, status, verdict, reason in (
                ("TERM", 2, "fault", "compiler interrupted (exit status 143)"),
                ("KILL", 2, "fault", "compiler interrupted (exit status 137)"),
                ("error", 1, "rejected", "does not compile"),
                ("timeout", 1, "rejected", "timeout: over 30 minutes"),
            ):
                with self.subTest(outcome=outcome):
                    result = subprocess.run(
                        ["bash", "tools/check.sh", "proofs/sample.lean", "verdict.json"],
                        cwd=root, capture_output=True, text=True, timeout=10,
                        env={
                            "PATH": f"{tools}:{os.environ.get('PATH', os.defpath)}",
                            "OMA_FC": str(fc),
                            "COMPILER_OUTCOME": outcome,
                        },
                    )
                    report = json.loads((root / "verdict.json").read_text())
                    self.assertEqual(
                        (result.returncode, report["verdict"], report["reason"]),
                        (status, verdict, reason),
                    )
                    if outcome != "timeout":
                        self.assertIn("synthetic compiler diagnostic", report["log"])


if __name__ == "__main__":
    unittest.main()
