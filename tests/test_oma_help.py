import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


OMA = Path(__file__).resolve().parents[1] / "tools" / "oma.sh"


class OmaHelpTests(unittest.TestCase):
    def test_relative_invocation_from_subdirectory(self):
        with tempfile.TemporaryDirectory(prefix="oma help ") as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "scratch").mkdir()
            shutil.copyfile(OMA, root / "tools" / "oma.sh")

            result = subprocess.run(
                ["bash", "../tools/oma.sh", "help"],
                cwd=root / "scratch",
                env={**os.environ, "CDPATH": ""},
                capture_output=True,
                text=True,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tools/oma.sh setup", result.stdout)


if __name__ == "__main__":
    unittest.main()
