#!/usr/bin/env python3
"""Run the shell command printed in an explore scratch file."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PREFIX = "-- Run it with:  "


class ExploreCommandTest(unittest.TestCase):
    def test_scratch_command_preserves_paths_with_spaces(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch).resolve() / "checkout with spaces"
            for directory in ("tools", "proofs", "bin", ".oma/formal-conjectures", "override checkout"):
                (root / directory).mkdir(parents=True)
            shutil.copy2(ROOT / "tools/oma.sh", root / "tools/oma.sh")
            (root / "proofs/fixture.lean").write_text(
                "import Mathlib\n-- type_of% @fixture\n", encoding="utf-8",
            )
            lake = root / "bin/lake"
            lake.write_text('#!/bin/bash\nprintf "%s\\n" "$PWD" "$@"\n', encoding="utf-8")
            lake.chmod(0o755)
            env = dict(os.environ, PATH=f"{lake.parent}{os.pathsep}{os.environ['PATH']}")
            env.pop("CDPATH", None)
            env.pop("OMA_FC", None)

            subprocess.run(["bash", "tools/oma.sh", "explore", "fixture"], cwd=root,
                           env=env, check=True, capture_output=True, text=True)
            generated = root / ".oma/scratch/fixture.lean"
            command = next(
                line[len(PREFIX):] for line in generated.read_text(encoding="utf-8").splitlines()
                if line.startswith(PREFIX)
            )
            for override in (None, root / "override checkout"):
                with self.subTest(override=override):
                    command_env = env if override is None else dict(env, OMA_FC=str(override))
                    result = subprocess.run(["bash", "-c", command], cwd=root, env=command_env,
                                            check=True, capture_output=True, text=True)
                    checkout = override or root / ".oma/formal-conjectures"
                    self.assertEqual(result.stdout.splitlines(), [str(checkout), "env", "lean", str(generated)])


if __name__ == "__main__":
    unittest.main()
