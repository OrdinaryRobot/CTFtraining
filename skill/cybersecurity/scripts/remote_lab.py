#!/usr/bin/env python3
"""Helper for the authorized remote CTF lab over SSH (stdlib only).

Reads CTF_LAB_HOST / CTF_LAB_WORKDIR / CTF_LAB_PYTHON from a local env file
(default: .private/remote-lab.env, override with CTF_LAB_ENV_FILE).

Usage:
    python skill/cybersecurity/scripts/remote_lab.py check
    python skill/cybersecurity/scripts/remote_lab.py run "<shell command>"
    python skill/cybersecurity/scripts/remote_lab.py put <local_path> [remote_rel_dir]
    python skill/cybersecurity/scripts/remote_lab.py get <remote_rel_path> <local_path>
"""
from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ENV = ROOT / ".private" / "remote-lab.env"
SSH_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "StrictHostKeyChecking=accept-new"]


def load_config() -> dict[str, str]:
    env_path = Path(os.environ.get("CTF_LAB_ENV_FILE", str(DEFAULT_ENV)))
    if not env_path.is_file():
        raise SystemExit(f"ERROR: env file not found: {env_path}. Create it from references/workflow.md")
    cfg: dict[str, str] = {}
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        cfg[key.strip()] = value.strip().strip('"').strip("'")
    for key in ("CTF_LAB_HOST", "CTF_LAB_WORKDIR"):
        if not cfg.get(key):
            raise SystemExit(f"ERROR: missing {key} in {env_path}")
    return cfg


def ssh_base(cfg: dict[str, str]) -> list[str]:
    return ["ssh", *SSH_OPTS, cfg["CTF_LAB_HOST"]]


def run_cmd(cfg: dict[str, str], command: str, *, cwd: bool = True) -> int:
    remote = f"cd {shlex.quote(cfg['CTF_LAB_WORKDIR'])} && {command}" if cwd else command
    proc = subprocess.run([*ssh_base(cfg), remote])
    return proc.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="verify SSH connectivity and remote workdir")
    p_run = sub.add_parser("run", help="run a non-interactive shell command remotely")
    p_run.add_argument("remote_command")
    p_put = sub.add_parser("put", help="copy a local file into the remote workdir")
    p_put.add_argument("local_path")
    p_put.add_argument("remote_rel_dir", nargs="?", default="challenges")
    p_get = sub.add_parser("get", help="copy a file from the remote workdir to local path")
    p_get.add_argument("remote_rel_path")
    p_get.add_argument("local_path")
    args = ap.parse_args()

    cfg = load_config()
    if args.cmd == "check":
        cmd = (
            "echo CONNECTED; hostname; uname -srm; "
            "test -d \"$WORKDIR\" && echo WORKDIR_OK || echo WORKDIR_MISSING; "
            "test -x \"$PY\" && \"$PY\" --version || echo PYTHON_MISSING"
        ).replace("$WORKDIR", shlex.quote(cfg["CTF_LAB_WORKDIR"])).replace(
            "$PY", shlex.quote(cfg.get("CTF_LAB_PYTHON", cfg["CTF_LAB_WORKDIR"] + "/venv/bin/python"))
        )
        return run_cmd(cfg, cmd, cwd=False)

    if args.cmd == "run":
        return run_cmd(cfg, args.remote_command)

    if args.cmd == "put":
        local = Path(args.local_path)
        if not local.is_file():
            raise SystemExit(f"ERROR: local file not found: {local}")
        remote_dir = args.remote_rel_dir.rstrip("/")
        if remote_dir.startswith("/") or ".." in Path(remote_dir).parts:
            raise SystemExit("ERROR: remote_rel_dir must be a relative path inside CTF_LAB_WORKDIR")
        mk = run_cmd(cfg, f"mkdir -p {shlex.quote(remote_dir)}")
        if mk != 0:
            return mk
        target = f"{cfg['CTF_LAB_HOST']}:{cfg['CTF_LAB_WORKDIR']}/{remote_dir}/{local.name}"
        return subprocess.run(["scp", *SSH_OPTS, "-q", str(local), target]).returncode

    if args.cmd == "get":
        remote_rel = args.remote_rel_path.lstrip("/")
        if ".." in Path(remote_rel).parts:
            raise SystemExit("ERROR: remote path must stay inside CTF_LAB_WORKDIR")
        out = Path(args.local_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        source = f"{cfg['CTF_LAB_HOST']}:{cfg['CTF_LAB_WORKDIR']}/{remote_rel}"
        return subprocess.run(["scp", *SSH_OPTS, "-q", source, str(out)]).returncode

    return 2


if __name__ == "__main__":
    sys.exit(main())
