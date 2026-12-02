"""Credit reporting waits for GitHub to confirm the merge."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


CREDIT = Path(__file__).resolve().parents[1] / "tools/credit.sh"
PULL = "repos/owner/repo/pulls/17"
MERGE = "b" * 40


class CreditMergeVisibility(unittest.TestCase):
    def run_credit(self, merged):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            pr = {
                "number": 17, "merged": merged, "base": {"ref": "main"},
                "head": {"sha": "a" * 40}, "merge_commit_sha": MERGE,
                "user": {"login": "author"},
            }
            (root / "pr.json").write_text(json.dumps(pr))
            replies = {
                "gh": (
                    '#!/bin/sh\nprintf "%s\\n" "$2" >> calls\n'
                    'case "$2" in\n'
                    f'  {PULL}) cat pr.json ;;\n'
                    f'  repos/owner/repo/commits/{MERGE})\n'
                    '    echo \'{"commit":{"message":"Landed (#17)"},"parents":[{}]}\' ;;\n'
                    f'  {PULL}/files)\n'
                    '    echo \'[{"filename":"statements/sample.lean","status":"added"}]\' ;;\n'
                    '  *) exit 99 ;;\nesac\n'
                ),
                "curl": (
                    '#!/bin/sh\necho verdict >> calls\n'
                    'if [ "$MERGED" = true ]; then echo \'{"ok":true}\'; '
                    'else echo \'{"error":"not_merged"}\'; fi\n'
                ),
                "sleep": "#!/bin/sh\nexit 0\n",
            }
            for name, source in replies.items():
                path = root / name
                path.write_text(source)
                path.chmod(0o755)
            env = {key: os.environ[key] for key in ("HOME", "PATH") if key in os.environ}
            env.update(PATH=f"{root}:{env['PATH']}", REPO="owner/repo",
                       CREDIT_RETRY_FILE=str(root / "retry"), MERGED=json.dumps(merged))
            result = subprocess.run(
                ["bash", CREDIT, "17"], cwd=root, env=env, capture_output=True, text=True, timeout=10,
            )
            return result, (root / "calls").read_text().splitlines()

    def test_open_pull_request_remains_retryable_without_reporting_credit(self):
        result, calls = self.run_credit(False)
        self.assertGreaterEqual(len(calls), 1)
        self.assertEqual(set(calls), {PULL})
        self.assertLessEqual(len(calls), 3)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("GitHub has not confirmed the merge", result.stderr)

    def test_confirmed_merge_is_reported(self):
        result, calls = self.run_credit(True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls.count(PULL), 1)
        self.assertEqual(calls[-1], "verdict")


if __name__ == "__main__":
    unittest.main()
