import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check.sh"


class CheckerVerdictEncodingTest(unittest.TestCase):
    def test_non_utf8_compiler_diagnostic(self):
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
            subprocess.run(["git", "init", "-q", "--template=", fc], check=True)
            subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "fixture", "--allow-empty", "--no-gpg-sign"], cwd=fc, check=True,
            )
            pin = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=fc, text=True).strip()
            (root / "data" / "catalog.json").write_text(json.dumps({"meta": {"upstreamCommit": pin}}))
            (root / "proofs").mkdir()
            (root / "proofs" / "sample.lean").write_text("-- Synthetic checker input\n")

            (tools / "timeout").write_text('#!/bin/bash\nshift\nexec "$@"\n')
            (tools / "lake").write_text("#!/bin/bash\nprintf 'diagnostic: \\316\\273 \\377\\n' >&2\nexit 1\n")
            for name in ("timeout", "lake"):
                (tools / name).chmod(0o755)
            env = dict(os.environ, PATH=f"{tools}{os.pathsep}{os.environ['PATH']}", OMA_FC=str(fc))

            for arguments in ([], ["verdict.json"]):
                with self.subTest(output="file" if arguments else "stdout"):
                    result = subprocess.run(
                        ["bash", "tools/check.sh", "proofs/sample.lean", *arguments],
                        cwd=root, env=env, capture_output=True, timeout=10,
                    )
                    self.assertEqual(result.returncode, 1, result.stderr)
                    output = (root / arguments[0]).read_bytes() if arguments else result.stdout
                    report = json.loads(output.decode("utf-8"))
                    self.assertEqual(report["verdict"], "rejected")
                    self.assertEqual(report["reason"], "does not compile")
                    self.assertEqual(report["log"], "diagnostic: λ �")


if __name__ == "__main__":
    unittest.main()
