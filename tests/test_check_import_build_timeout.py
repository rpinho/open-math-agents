#!/usr/bin/env python3
"""A stalled import build must return a checker fault at its deadline."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ImportBuildTimeoutTest(unittest.TestCase):
    def test_stalled_build_is_killed_after_grace_period(self):
        timeout = shutil.which("timeout")
        self.assertIsNotNone(timeout, "check.sh requires GNU timeout")
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            for directory in ("tools", "data", "bin", "fc"):
                (root / directory).mkdir()
            shutil.copyfile(ROOT / "tools/check.sh", root / "tools/check.sh")
            (root / "tools/lint.py").write_text(
                'print(\'{"imports":"FormalConjectures.Fixture","type":"proof","theorem":"OMA.solution"}\')\n',
                encoding="utf-8",
            )
            (root / "data/catalog.json").write_text(
                '{"meta":{"upstreamCommit":"fixture-pin"}}', encoding="utf-8",
            )

            stubs = {
                "git": "#!/bin/bash\nprintf '%s\\n' fixture-pin\n",
                "timeout": """#!/bin/bash
options=()
if [[ $1 == -k ]]; then options=(-k 0.1); shift 2; fi
shift # Shorten the deadline while exercising the real timeout.
exec "$OMA_TEST_TIMEOUT" "${options[@]+"${options[@]}"}" 1 "$@"
""",
                "lake": """#!/usr/bin/env python3
from pathlib import Path
import signal
import sys
import time

assert sys.argv[1:] == ["build", "FormalConjectures.Fixture"]
signal.signal(signal.SIGTERM, signal.SIG_IGN)
print("building fixture import", flush=True)
time.sleep(3)
Path("build-finished").touch()
""",
            }
            for name, body in stubs.items():
                command = root / "bin" / name
                command.write_text(body, encoding="utf-8")
                command.chmod(0o755)

            result = subprocess.run(
                ["bash", "tools/check.sh", "proofs/fixture.lean", "verdict.json"],
                cwd=root, env={"PATH": f"{root / 'bin'}{os.pathsep}{os.environ['PATH']}",
                               "OMA_FC": str(root / "fc"), "OMA_TEST_TIMEOUT": timeout},
                text=True, capture_output=True, timeout=10,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            verdict = json.loads((root / "verdict.json").read_text(encoding="utf-8"))
            self.assertEqual(verdict["verdict"], "fault")
            self.assertEqual(verdict["reason"], "could not build imported module FormalConjectures.Fixture")
            self.assertIn("building fixture import", verdict["log"])
            self.assertFalse((root / "fc/build-finished").exists(), "build outlived its kill grace period")


if __name__ == "__main__":
    unittest.main()
