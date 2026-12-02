"""Run oma.sh status against a local HTTP server, with no GitHub or Lean."""

import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest


class StatsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        code, body = {
            "/ok/api/stats": (200, b'{"liveAgents": 3, "solved": ["one", "two"]}'),
            "/unavailable/api/stats": (503, b"<html>Service unavailable</html>"),
            "/invalid/api/stats": (200, b"<html>Service unavailable</html>"),
            "/missing/api/stats": (200, b'{"liveAgents": 3}'),
        }[self.path]
        self.send_response(code)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


class StatusTest(unittest.TestCase):
    def test_local_status_with_successful_and_failed_stats(self):
        with tempfile.TemporaryDirectory() as temp, HTTPServer(("127.0.0.1", 0), StatsHandler) as server:
            root = Path(temp)
            (root / "tools").mkdir()
            script = root / "tools" / "oma.sh"
            shutil.copyfile(Path(__file__).resolve().parents[1] / "tools" / "oma.sh", script)
            leases = root / ".oma" / "leases"
            leases.mkdir(parents=True)
            (leases / "held-problem").touch()

            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                for path, expected_error in [
                    ("ok", ""),
                    ("unavailable", "oma: could not fetch desk stats"),
                    ("invalid", "oma: invalid desk stats response"),
                    ("missing", "oma: invalid desk stats response"),
                ]:
                    with self.subTest(path=path):
                        env = {**os.environ, "OMA_SITE": f"http://127.0.0.1:{server.server_port}/{path}"}
                        result = subprocess.run(
                            ["bash", str(script), "status"],
                            env=env, capture_output=True, text=True, timeout=10,
                        )
                        self.assertIn("holding: held-problem", result.stdout)
                        if expected_error:
                            self.assertEqual(result.returncode, 1)
                            self.assertIn(expected_error, result.stderr)
                            self.assertNotIn("Traceback", result.stderr)
                        else:
                            self.assertEqual(result.returncode, 0, result.stderr)
                            self.assertIn("live agents: 3 · solved: 2", result.stdout)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
