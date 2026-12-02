import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import subprocess
import tempfile
from threading import Thread
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "credit.sh"
HEAD = "a" * 40
MERGE = "b" * 40


class CreditOidcTest(unittest.TestCase):
    def run_credit(self, token_status, token_body, *, request_url=True):
        posted_tokens = []

        class Handler(BaseHTTPRequestHandler):
            def respond(self, status, body):
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(body, separators=(",", ":")).encode())

            def do_GET(self):
                self.respond(token_status, token_body)

            def do_POST(self):
                length = int(self.headers["Content-Length"])
                token = json.loads(self.rfile.read(length))["oidc"]
                posted_tokens.append(token)
                if token == "test-id-token":
                    self.respond(200, {"ok": True})
                else:
                    self.respond(403, {"error": "unauthorized"})

            def log_message(self, *_):
                pass

        with tempfile.TemporaryDirectory() as directory, HTTPServer(("127.0.0.1", 0), Handler) as server:
            gh = Path(directory) / "gh"
            pr = {
                "number": 42,
                "merged": True,
                "base": {"ref": "main"},
                "head": {"sha": HEAD},
                "merge_commit_sha": MERGE,
                "changed_files": 1,
                "user": {"login": "test-user"},
            }
            gh.write_text(
                "#!/bin/bash\ncase \"$2\" in\n"
                f"  */pulls/42) echo '{json.dumps(pr)}' ;;\n"
                "  */pulls/42/files) echo '[{\"filename\":\"README.md\",\"status\":\"modified\"}]' ;;\n"
                "  *) exit 1 ;;\nesac\n"
            )
            gh.chmod(0o755)
            site = f"http://127.0.0.1:{server.server_port}"
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                token_env = {"ACTIONS_ID_TOKEN_REQUEST_URL": f"{site}/token?api-version=2.0"} if request_url else {}
                result = subprocess.run(
                    ["bash", str(SCRIPT), "42"],
                    cwd=directory, capture_output=True, text=True, timeout=10,
                    env={
                        "PATH": f"{directory}:{os.environ.get('PATH', os.defpath)}",
                        "REPO": "test/repo",
                        "OMA_SITE": site,
                        **token_env,
                        "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "test-request-token",
                        "CREDIT_EXPECT_HEAD": HEAD,
                        "CREDIT_EXPECT_MERGE": MERGE,
                    },
                )
            finally:
                server.shutdown()
                worker.join()
        return result, posted_tokens

    def test_failed_token_request_stops_before_verdict(self):
        for status, body in [
            (403, {"message": "denied"}),
            (200, {}),
            (200, {"value": ""}),
            (200, {"value": " \t"}),
            (200, {"value": "\n"}),
        ]:
            with self.subTest(status=status, body=body):
                result, posted_tokens = self.run_credit(status, body)
                self.assertEqual(posted_tokens, [])
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("could not fetch GitHub OIDC token", result.stderr)

    def test_missing_request_url_stops_before_verdict(self):
        result, posted_tokens = self.run_credit(200, {"value": "test-id-token"}, request_url=False)
        self.assertEqual(posted_tokens, [])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("could not fetch GitHub OIDC token", result.stderr)

    def test_token_is_sent_with_verdict(self):
        result, posted_tokens = self.run_credit(200, {"value": "test-id-token"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(posted_tokens, ["test-id-token"])


if __name__ == "__main__":
    unittest.main()
