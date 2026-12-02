import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest


CREDIT = Path(__file__).resolve().parents[1] / "tools" / "credit.sh"


class CreditVerdictResponseTest(unittest.TestCase):
    def post_credit(self, status, body, *, truncated=False):
        class VerdictHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_response(status)
                self.send_header("Content-Length", str(len(body) + int(truncated)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        with tempfile.TemporaryDirectory() as work, HTTPServer(("127.0.0.1", 0), VerdictHandler) as server:
            gh = Path(work) / "gh"
            gh.write_text(r'''#!/bin/sh
case "$2" in
  */pulls/17)
    printf '%s\n' '{"number":17,"merged":true,"merge_commit_sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}' ;;
  */pulls/17/files) printf '%s\n' '[]' ;;
  */commits/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa)
    printf '%s\n' '{"commit":{"message":"fixture (#17)"},"parents":[{}]}' ;;
  *) exit 1 ;;
esac
''')
            gh.chmod(0o755)
            env = {
                "PATH": f"{work}{os.pathsep}{os.environ['PATH']}",
                "REPO": "example/repo",
                "OMA_SITE": f"http://127.0.0.1:{server.server_port}",
            }
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            try:
                return subprocess.run(
                    ["bash", str(CREDIT), "17"], cwd=work, env=env,
                    capture_output=True, text=True, timeout=10,
                )
            finally:
                server.shutdown()
                worker.join()

    def test_transient_refusal_is_retryable(self):
        result = self.post_credit(409, b'{"error":"not_merged"}')
        self.assertIn('"not_merged"', result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_interrupted_response_is_retryable(self):
        result = self.post_credit(200, b'{"ok":true}', truncated=True)
        self.assertIn("curl: (18)", result.stderr or result.stdout)
        self.assertNotEqual(result.returncode, 0)

    def test_complete_acknowledgment_succeeds(self):
        result = self.post_credit(200, b'{"ok": true}')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
