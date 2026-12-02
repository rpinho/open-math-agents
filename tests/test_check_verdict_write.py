#!/usr/bin/env python3
"""Check that a verdict write failure is a checker fault."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check.sh"


class VerdictWriteTest(unittest.TestCase):
    def test_verdict_must_be_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("bin", "data", "fc", "tools", "out"):
                (root / name).mkdir()
            shutil.copy2(CHECK, root / "tools" / "check.sh")
            (root / "data" / "catalog.json").write_text('{"meta":{"upstreamCommit":"fixture"}}')
            (root / "tools" / "lint.py").write_text(
                "import json, os, sys\n"
                "if os.environ['CHECK_RESULT'] == 'lint-rejected':\n"
                "    print(json.dumps(dict(ok=False, errors=['invalid fixture'])))\n"
                "    sys.exit(1)\n"
                "kind = 'statement' if sys.argv[1].startswith('statements/') else 'proof'\n"
                "print(json.dumps(dict(ok=True, type=kind, imports='Mathlib', theorem='Fixture.main')))\n"
            )
            for name, body in (
                ("git", "printf 'fixture\\n'\n"),
                ("timeout", 'shift\nexec "$@"\n'),
                ("lake", '''if [ "$CHECK_RESULT" = compiler-rejected ]; then exit 1; fi
grep '^#print "OMA_AUDIT_' "${@: -1}" || true
printf "'Fixture.main' does not depend on any axioms\\n"
'''),
            ):
                path = root / "bin" / name
                path.write_text("#!/usr/bin/env bash\n" + body)
                path.chmod(0o755)
            env = dict(os.environ, PATH=f"{root / 'bin'}{os.pathsep}{os.environ['PATH']}", OMA_FC=str(root / "fc"))

            for directory in ("proofs", "statements"):
                candidate = f"{directory}/fixture.lean"
                (root / directory).mkdir()
                (root / candidate).write_text("-- compiler fixture\n")
                (root / "fc" / "lakefile.toml").touch()
                for scenario, status, verdict in (
                    ("accepted", 0, "accepted"),
                    ("compiler-rejected", 1, "rejected"),
                    ("lint-rejected", 1, "rejected"),
                ):
                    output = f"{directory}-{scenario}.json"
                    for destination, expected in ((output, status), ("out", 2)):
                        with self.subTest(candidate=candidate, scenario=scenario, output=destination):
                            result = subprocess.run(
                                ["bash", "tools/check.sh", candidate, destination],
                                cwd=root, env=dict(env, CHECK_RESULT=scenario),
                                capture_output=True, text=True, timeout=10,
                            )
                            self.assertEqual(result.returncode, expected, result.stderr)
                            if expected == 2:
                                self.assertIn(f"/{destination}:", result.stderr)
                            else:
                                written = json.loads((root / destination).read_text())
                                self.assertEqual(written["verdict"], verdict)


if __name__ == "__main__":
    unittest.main()
