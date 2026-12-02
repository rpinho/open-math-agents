import json
from pathlib import Path
import subprocess
import tempfile
from textwrap import dedent
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/check-proof.yml"


class CheckProofWorkflowTest(unittest.TestCase):
    def run_record_step(self, verdict):
        step = WORKFLOW.read_text().split("      - name: Record PR number\n", 1)[1]
        run = step.split("        run: |\n", 1)[1].split("\n      - ", 1)[0]
        script = dedent(run).replace("${{ github.event.pull_request.number }}", "123")
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            path = work / "verdict.json"
            if verdict is not None:
                path.write_text(verdict, encoding="utf-8")
            result = subprocess.run(
                ["bash", "-e", "-o", "pipefail", "-c", script],
                cwd=work, capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((work / "pr.txt").read_text(), "123\n")
            return path.read_text(encoding="utf-8"), result.stdout

    def test_unusable_verdict_becomes_a_fault(self):
        reason = "checker produced no verdict"
        for verdict in (
            None, "", '{"verdict":', "[]", '{"verdict":"accepted"}',
            '{"verdict":"accepted","reason":null}', '{"verdict":"unknown","reason":"fixture"}',
        ):
            with self.subTest(verdict=verdict):
                artifact, log = self.run_record_step(verdict)
                self.assertEqual(json.loads(artifact), {"verdict": "fault", "reason": reason})
                self.assertEqual(log, f"fault - {reason}\n")

    def test_valid_verdict_is_preserved(self):
        for outcome in ("accepted", "rejected", "fault"):
            with self.subTest(outcome=outcome):
                original = json.dumps({"verdict": outcome, "reason": "fixture", "log": "extra"})
                artifact, log = self.run_record_step(original)
                self.assertEqual(artifact, original)
                self.assertEqual(log, f"{outcome} - fixture\n")


if __name__ == "__main__":
    unittest.main()
