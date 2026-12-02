import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "credit.sh"


class CreditPayloadTest(unittest.TestCase):
    def test_large_file_patch_is_omitted_from_credit(self):
        head, merge = "a" * 40, "b" * 40
        pr = {
            "number": 42,
            "merged": True,
            "base": {"ref": "main"},
            "head": {"sha": head},
            "merge_commit_sha": merge,
            "changed_files": 1,
            "user": {"login": "test-user"},
            "body": "Credit metadata",
        }
        file = {"filename": "statements/sample.lean", "status": "added"}
        patch = "@@ -0,0 +1,768 @@\n" + ("+" + "x" * 256 + "\n") * 768
        real_jq = shutil.which("jq")
        self.assertIsNotNone(real_jq, "the credit script requires jq")

        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            (work / "pr.json").write_text(json.dumps(pr))
            (work / "files.json").write_text(json.dumps([{**file, "patch": patch}]))
            (work / "gh").write_text('''#!/bin/bash
case "$1 $2" in
  'api repos/test/repo/pulls/42') cat pr.json ;;
  'api repos/test/repo/pulls/42/files') cat files.json ;;
  *) exit 1 ;;
esac
''')
            (work / "curl").write_text('''#!/bin/bash
[[ " $* " == *' --data @credit.json '* ]] || exit 1
cp credit.json posted.json
printf '{"ok":true}\\n'
''')
            # Model the Linux per-argument limit when running the test on macOS.
            (work / "jq").write_text('''#!/usr/bin/env python3
import os
import sys
if any(len(os.fsencode(arg)) >= 128 * 1024 for arg in sys.argv[1:]):
    sys.exit("jq: argument list too long")
os.execv(os.environ["REAL_JQ"], sys.argv)
''')
            for tool in ("gh", "curl", "jq"):
                (work / tool).chmod(0o755)

            result = subprocess.run(
                ["bash", str(SCRIPT), "42"], cwd=work, capture_output=True, text=True, timeout=10,
                env={
                    "PATH": f"{directory}:{os.environ.get('PATH', os.defpath)}",
                    "REAL_JQ": real_jq,
                    "REPO": "test/repo",
                    "CREDIT_EXPECT_HEAD": head,
                    "CREDIT_EXPECT_MERGE": merge,
                },
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads((work / "posted.json").read_text())
            self.assertEqual(payload["pr"], 42)
            self.assertEqual(payload["mergeSha"], merge)
            self.assertEqual(payload["body"], pr["body"])
            self.assertEqual(payload["files"], [file])


if __name__ == "__main__":
    unittest.main()
