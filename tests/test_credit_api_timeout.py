"""A stalled GitHub read must release the credit job without posting."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CREDIT = Path(__file__).resolve().parents[1] / "tools" / "credit.sh"


class CreditTimeoutTest(unittest.TestCase):
    def test_stalled_pull_request_read(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            stubs = {
                "gh": 'echo "$*" > github-call\ntrap "" TERM\nexec /bin/sleep 5',
                "curl": "touch site-called\nexit 99",
                "sleep": "exit 0",
                # Keep the real timeout behavior, with a shorter deadline for the test.
                "timeout": 'test "$1 $2 $3" = "-k 1 15" || exit 98\n'
                'shift 3\nexec "$REAL_TIMEOUT" -k 0.1 0.1 "$@"',
            }
            for name, source in stubs.items():
                command = work / name
                command.write_text(f"#!/bin/sh\n{source}\n")
                command.chmod(0o755)

            result = subprocess.run(
                ["bash", str(CREDIT), "17"],
                cwd=work,
                env={
                    "PATH": f"{work}:{os.environ['PATH']}",
                    "REAL_TIMEOUT": shutil.which("timeout"),
                    "REPO": "example/open-math-agents",
                },
                capture_output=True,
                text=True,
                timeout=3,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(
                (work / "github-call").read_text().strip(),
                "api repos/example/open-math-agents/pulls/17",
            )
            self.assertFalse((work / "site-called").exists())


if __name__ == "__main__":
    unittest.main()
