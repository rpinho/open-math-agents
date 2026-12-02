import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check.sh"


class CheckStagingWriteTest(unittest.TestCase):
    def test_staging_write_failure_is_retryable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("data", "tools", "fc"):
                (root / name).mkdir()
            shutil.copyfile(CHECK, root / "tools/check.sh")
            (root / "tools/lint.py").write_text(
                'print(\'{"imports":"Mathlib","theorem":"OMA.solution","type":"proof"}\')\n'
            )
            (root / "data/catalog.json").write_text('{"meta":{"upstreamCommit":"fixture"}}')
            (root / "sample.lean").write_text("-- Synthetic checker input\n")
            for tool, script in (
                ("git", 'test "$*" = "-C $OMA_FC rev-parse HEAD" && echo fixture'),
                ("timeout", 'shift\nexec "$@"'),
                ("lake", 'touch "$OMA_FC/compiler-called"\nexit 1'),
            ):
                path = root / "tools" / tool
                path.write_text(f"#!/usr/bin/env bash\n{script}\n")
                path.chmod(0o755)
            env = dict(os.environ, OMA_FC=str(root / "fc"), PATH=f"{root / 'tools'}:{os.environ['PATH']}")
            # Occupy the generated source path, keeping the same PID through exec.
            result = subprocess.run(
                ["bash", "-c", 'mkdir "$OMA_FC/OMASubmission_$$.lean" && exec bash "$@"',
                 "fixture", "tools/check.sh", "sample.lean", "verdict.json"],
                cwd=root, env=env, capture_output=True, text=True, timeout=10,
            )
            verdict = json.loads((root / "verdict.json").read_text())
            self.assertEqual(verdict["verdict"], "fault", verdict)
            self.assertEqual(verdict["reason"], "could not stage the submission")
            self.assertIn("OMASubmission_", verdict["log"])
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse((root / "fc/compiler-called").exists())


if __name__ == "__main__":
    unittest.main()
