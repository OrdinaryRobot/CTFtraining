#!/usr/bin/env python3
"""Synchronize local skill/ with the team skill hub on the authorized server.

Config is read from .private/remote-lab.env (override with CTF_LAB_ENV_FILE):
    CTF_LAB_HOST=<user>@<host>
    CTF_LAB_SKILL_HUB=/srv/ctf-collab/repos/skill.git
    CTF_LAB_SKILL_MIRROR=/srv/ctf-collab/skill

Usage:
    python skill/cybersecurity/scripts/sync_skills.py status
    python skill/cybersecurity/scripts/sync_skills.py pull
    python skill/cybersecurity/scripts/sync_skills.py push -m "docs(skill): ..."
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILL_DIR = ROOT / "skill"
DEFAULT_ENV = ROOT / ".private" / "remote-lab.env"
IGNORE_NAMES = {".git", "__pycache__", ".DS_Store", "Thumbs.db"}


def load_config() -> dict[str, str]:
    env_path = Path(os.environ.get("CTF_LAB_ENV_FILE", str(DEFAULT_ENV)))
    if not env_path.is_file():
        raise SystemExit(f"ERROR: env file not found: {env_path}")
    cfg: dict[str, str] = {}
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        cfg[key.strip()] = value.strip().strip('"').strip("'")
    for key in ("CTF_LAB_HOST", "CTF_LAB_SKILL_HUB"):
        if not cfg.get(key):
            raise SystemExit(f"ERROR: missing {key} in {env_path}")
    return cfg


def hub_url(cfg: dict[str, str]) -> str:
    host = cfg["CTF_LAB_HOST"]
    path = cfg["CTF_LAB_SKILL_HUB"]
    if not path.startswith("/"):
        path = "/" + path
    return f"ssh://{host}{path}"


def git(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=str(cwd) if cwd else None, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )


def copy_skill_tree(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for entry in src.iterdir():
        if entry.name in IGNORE_NAMES:
            continue
        target = dst / entry.name
        if entry.is_dir():
            if target.exists() and not target.is_dir():
                target.unlink()
            shutil.copytree(
                entry, target, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns(*IGNORE_NAMES),
            )
        else:
            shutil.copy2(entry, target)


def clone_hub(url: str, dest: Path) -> None:
    proc = git(["clone", "--quiet", "--depth", "1", "--branch", "main", url, str(dest)])
    if proc.returncode != 0:
        raise SystemExit(f"ERROR: git clone failed:\n{proc.stdout}")


def cmd_status(cfg: dict[str, str]) -> int:
    files = [p for p in SKILL_DIR.rglob("*") if p.is_file() and ".git" not in p.parts]
    print(f"local skill files: {len(files)} ({SKILL_DIR})")
    proc = git(["ls-remote", "--heads", hub_url(cfg), "main"])
    if proc.returncode != 0:
        print(f"remote hub check: ERROR\n{proc.stdout}")
        return 1
    print(f"remote hub main: {proc.stdout.strip() or '(empty)'}")
    return 0


def cmd_pull(cfg: dict[str, str]) -> int:
    url = hub_url(cfg)
    with tempfile.TemporaryDirectory(prefix="skill-hub-") as td:
        repo = Path(td) / "hub"
        clone_hub(url, repo)
        copy_skill_tree(repo, SKILL_DIR)
    print(f"pulled hub main into {SKILL_DIR}")
    print("note: local-only files were kept; review changes before committing.")
    return 0


def cmd_push(cfg: dict[str, str], message: str, author_name: str, author_email: str) -> int:
    url = hub_url(cfg)
    last_err = ""
    for attempt in range(2):
        with tempfile.TemporaryDirectory(prefix="skill-hub-") as td:
            repo = Path(td) / "hub"
            clone_hub(url, repo)
            for child in repo.iterdir():
                if child.name == ".git":
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
            copy_skill_tree(SKILL_DIR, repo)
            add = git(["add", "-A"], cwd=repo)
            if add.returncode != 0:
                print(add.stdout, file=sys.stderr)
                return 1
            status = git(["status", "--porcelain"], cwd=repo)
            if not status.stdout.strip():
                print("nothing to push: hub already matches local skill/")
                return 0
            ident = ["-c", f"user.name={author_name}", "-c", f"user.email={author_email}"]
            commit = git([*ident, "commit", "-q", "-m", message], cwd=repo)
            if commit.returncode != 0:
                print(commit.stdout, file=sys.stderr)
                return 1
            push = git(["push", "-q", "origin", "main"], cwd=repo)
            if push.returncode == 0:
                print(f"pushed skill snapshot to hub main: {message}")
                return 0
            last_err = push.stdout.strip()
            if attempt == 0:
                print("push rejected (remote changed); retrying with fresh clone...")
    print(f"ERROR: push failed after retry:\n{last_err}", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="show local file count and remote main commit")
    sub.add_parser("pull", help="copy hub main snapshot into local skill/")
    p_push = sub.add_parser("push", help="snapshot local skill/ into hub main")
    p_push.add_argument("-m", "--message", default="docs(skill): sync team skills")
    p_push.add_argument("--author-name", default="ctf-team")
    p_push.add_argument("--author-email", default="ctf-team@localhost")
    args = ap.parse_args()

    cfg = load_config()
    if args.cmd == "status":
        return cmd_status(cfg)
    if args.cmd == "pull":
        return cmd_pull(cfg)
    if args.cmd == "push":
        return cmd_push(cfg, args.message, args.author_name, args.author_email)
    return 2


if __name__ == "__main__":
    sys.exit(main())
