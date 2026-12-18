#!/usr/bin/env python3
"""Create a new CTF training session from the controlled template.

Usage (from repository root):
    ctf-python tooling/scripts/new_session.py --platform picoCTF --category web \
        --slug first-web --split train --difficulty D2 --title "My first challenge" \
        --mode fast

Creates (never overwrites):
    memory/training/sessions/<YYYY>/<MM>/<YYYYMMDD>-<platform>-<category>-<slug>/
        record.md
        tool-log.jsonl
        scripts/.gitkeep
        artifacts/.gitkeep
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date as date_cls
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "tooling" / "templates" / "session.md"

CATEGORIES = ["web", "reverse", "pwn", "crypto", "forensics", "misc", "mobile", "blockchain", "osint", "ai-security"]
SPLITS = ["train", "validation", "test"]
DIFFICULTIES = ["D1", "D2", "D3", "D4", "D5"]
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def fail(msg: str) -> "NoReturn":  # type: ignore[name-defined]
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(2)


def yaml_basic(value: str) -> str:
    """Make a value safe inside a double-quoted YAML scalar (no newlines)."""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\r", " ").replace("\n", " ")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new CTF training session from template")
    parser.add_argument("--platform", required=True, help="lowercase platform/event slug, e.g. picoctf, nyu-ctf")
    parser.add_argument("--category", required=True, choices=CATEGORIES)
    parser.add_argument("--slug", required=True, help="lowercase task slug, e.g. ezsql")
    parser.add_argument("--split", required=True, choices=SPLITS)
    parser.add_argument("--difficulty", required=True, choices=DIFFICULTIES)
    parser.add_argument("--title", default="", help="challenge title (defaults to slug)")
    parser.add_argument("--mode", choices=["fast", "full"], default="fast",
                        help="execution mode: fast (daily default) or full (high-value/formal)")
    parser.add_argument("--date", default="", help="YYYY-MM-DD (defaults to today local date)")
    parser.add_argument("--source-url", default="", help="optional public challenge URL")
    args = parser.parse_args()

    platform = args.platform.strip().lower()
    slug = args.slug.strip().lower()
    if not SLUG_RE.match(platform):
        fail("--platform must be lowercase ASCII letters/digits/hyphens")
    if not SLUG_RE.match(slug):
        fail("--slug must be lowercase ASCII letters/digits/hyphens")

    if args.date:
        try:
            d = datetime.strptime(args.date, "%Y-%m-%d").date()
        except ValueError:
            fail("--date must be YYYY-MM-DD")
    else:
        d = date_cls.today()

    if not TEMPLATE.is_file():
        fail(f"template not found: {TEMPLATE}")

    now = datetime.now().astimezone().replace(microsecond=0)
    started_at = now.replace(year=d.year, month=d.month, day=d.day).isoformat()
    session_id = f"{d:%Y%m%d}-{platform}-{args.category}-{slug}"
    session_dir = ROOT / "memory" / "training" / "sessions" / f"{d:%Y}" / f"{d:%m}" / session_id

    if session_dir.exists():
        fail(f"session directory already exists (never overwrite): {session_dir.relative_to(ROOT)}")

    title = (args.title or slug).strip()
    text = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "{{SESSION_ID}}": session_id,
        "{{TITLE}}": yaml_basic(title),
        "{{SOURCE}}": yaml_basic(platform),
        "{{CATEGORY}}": args.category,
        "{{DIFFICULTY}}": args.difficulty,
        "{{SPLIT}}": args.split,
        "{{DATE}}": d.isoformat(),
        "{{EXECUTION_MODE}}": args.mode,
        "{{STARTED_AT}}": started_at,
    }
    for key, value in replacements.items():
        text = text.replace(key, value)
    # Optional source URL inside front matter; keep it quoted and escaped.
    if args.source_url:
        text = text.replace('source_url: ""', f'source_url: "{yaml_basic(args.source_url)}"', 1)

    try:
        session_dir.mkdir(parents=True, exist_ok=False)
        (session_dir / "scripts").mkdir()
        (session_dir / "artifacts").mkdir()
        with (session_dir / "record.md").open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        with (session_dir / "tool-log.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("")
        (session_dir / "scripts" / ".gitkeep").write_text("", encoding="utf-8")
        (session_dir / "artifacts" / ".gitkeep").write_text("", encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR creating session: {exc}", file=sys.stderr)
        return 1

    print(f"Created session: {session_id}")
    print(f"  {session_dir.relative_to(ROOT)}")
    print("Next:")
    print("  1. Fill template fields in record.md while you work.")
    print("  2. Append one JSON object per tool call to tool-log.jsonl.")
    print("  3. After solving: write experience/technique/failure entries and run check_repo.py --strict.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
