"""Exercise setup's pinned checkout and cache step using local Git repositories."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def commit(repo):
    git("-C", repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "-c", "core.hooksPath=/dev/null", "commit", "-q", "--no-gpg-sign", "--allow-empty", "-m", "pin")
    return git("-C", repo, "rev-parse", "HEAD")


with tempfile.TemporaryDirectory(prefix="oma-setup-pin-") as tmp:
    root = Path(tmp)
    for directory in ("tools", "data", "bin"):
        (root / directory).mkdir()
    client = root / "tools/oma.sh"
    shutil.copyfile(Path(__file__).resolve().parents[1] / "tools/oma.sh", client)

    for name, command in {
        "gh": "[ \"$*\" = 'api user --jq .login' ] && echo tester",
        "lake": "[ \"$*\" = 'exe cache get' ] && git rev-parse HEAD > .cache-pin",
    }.items():
        stub = root / "bin" / name
        stub.write_text(f"#!/bin/sh\n{command}\n")
        stub.chmod(0o755)

    origin = root / "origin"
    git("init", "-q", origin)
    commit(origin)
    checkout = root / "checkout"
    git("clone", "-q", "--depth=1", origin.as_uri(), checkout)
    pin = commit(origin)
    (root / "data/catalog.json").write_text(json.dumps({"meta": {"upstreamCommit": pin}}))

    env = dict(os.environ, OMA_FC=str(checkout), PATH=f"{root / 'bin'}:{os.environ['PATH']}")
    for remote, case in (
        (origin, "fetches a new pin"),
        (root / "missing", "reuses the checked-out pin with an unavailable remote"),
    ):
        git("-C", checkout, "remote", "set-url", "origin", remote.as_uri())
        cache_pin = checkout / ".cache-pin"
        cache_pin.unlink(missing_ok=True)
        result = subprocess.run(["bash", client, "setup"], env=env, capture_output=True, text=True, timeout=15)
        assert result.returncode == 0, f"setup {case}: {result.stderr}"
        assert git("-C", checkout, "rev-parse", "HEAD") == cache_pin.read_text().strip() == pin
        print(f"PASS setup {case}", flush=True)
