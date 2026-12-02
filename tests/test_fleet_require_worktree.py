#!/usr/bin/env python3
"""Run the fleet pane command with and without its worker worktree."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


fleet_source = Path(__file__).resolve().parents[1] / "tools" / "fleet.sh"
with tempfile.TemporaryDirectory(prefix="oma-fleet-") as scratch:
    root = Path(scratch).resolve()
    fleet = root / "tools" / "fleet.sh"
    fleet.parent.mkdir()
    shutil.copyfile(fleet_source, fleet)
    worker = root / ".oma" / "fleet" / "1"
    worker.mkdir(parents=True)
    marker = root / "agent-cwd"
    pane_status = root / "pane-status"

    tmux = root / "tmux"
    tmux.write_text('''#!/usr/bin/env bash
case "$1" in
  has-session) exit 1 ;;
  new-window)
    if [ "$OMA_TEST_REMOVE_WORKTREE" = 1 ]; then
      mv "$OMA_TEST_WORKTREE" "$OMA_TEST_WORKTREE.moved" || exit 1
    fi
    bash -c "${@: -1}"
    printf '%s\\n' "$?" > "$OMA_TEST_PANE_STATUS"
    ;;
esac
''', encoding="utf-8")
    tmux.chmod(0o755)
    env = dict(os.environ, PATH=f"{root}{os.pathsep}{os.environ['PATH']}",
               OMA_TEST_WORKTREE=str(worker), OMA_TEST_MARKER=str(marker),
               OMA_TEST_PANE_STATUS=str(pane_status),
               OMA_AGENT_CMD='printf "%s\\n" "$PWD" > "$OMA_TEST_MARKER"; exit 0; :')
    command = ["bash", str(fleet), "1"]
    subprocess.run(command, cwd=root, env=dict(env, OMA_TEST_REMOVE_WORKTREE="0"),
                   check=True, capture_output=True, timeout=10)
    assert marker.read_text(encoding="utf-8").strip() == str(worker)
    marker.rename(root / "first-agent-cwd")

    subprocess.run(command, cwd=root, env=dict(env, OMA_TEST_REMOVE_WORKTREE="1"),
                   check=True, capture_output=True, timeout=10)
    assert not marker.exists(), f"fleet launched the agent in {marker.read_text().strip()}"
    assert pane_status.read_text(encoding="utf-8").strip() == "1"

print("PASS fleet starts in its worktree and exits if the worktree is unavailable")
