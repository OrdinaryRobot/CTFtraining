#!/usr/bin/env python3
"""Hard stop check for repeated failures / no-information tool calls.

Reads a session's tool-log.jsonl (the format documented in
tooling/templates/tool-log.schema.json) and applies the AGENT.md 2.5
three-strike rule:

* three consecutive failed attempts with the same hypothesis_id, or
  with the same payload_class;
* three consecutive tool-log entries with info_gain explicitly false.

Exit codes: 0 = continue, 3 = STOP (human action required), 2 = usage/IO error.

Example:
  ctf-python tooling/scripts/loop_guard.py --log \
    memory/training/sessions/2026/12/<session>/tool-log.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

FAILURE_OUTCOMES = {"no_result", "error", "timeout"}


def load_log(path: Path) -> list[dict]:
    rows: list[dict] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON at line {line_no}: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"line {line_no} is not a JSON object")
        rows.append(obj)
    return rows


def evaluate(rows: list[dict], window: int = 3) -> list[str]:
    """Return stop reasons; empty means continue."""
    reasons: list[str] = []
    if len(rows) >= window:
        tail = rows[-window:]
        if all(row.get("info_gain") is False for row in tail):
            reasons.append(f"{window} consecutive entries with info_gain=false")

    # Look only at the trailing run of failed attempts (setup/success resets it).
    failed_tail: list[dict] = []
    for row in reversed(rows):
        if row.get("outcome") in FAILURE_OUTCOMES and row.get("hypothesis_id") not in {None, "", "NONE"}:
            failed_tail.append(row)
        else:
            break
    failed_tail.reverse()
    if len(failed_tail) >= window:
        tail = failed_tail[-window:]
        for field, label in (("hypothesis_id", "hypothesis"), ("payload_class", "payload class")):
            value = tail[-1].get(field)
            if value not in {None, "", "NONE"} and all(row.get(field) == value for row in tail):
                reasons.append(f"{window} consecutive failures for {label} `{value}`")
    return reasons


def main() -> int:
    ap = argparse.ArgumentParser(description="Three-strike loop guard for CTF training tool logs")
    ap.add_argument("--log", required=True, help="path to tool-log.jsonl")
    ap.add_argument("--window", type=int, default=3, help="consecutive count (default 3)")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON summary")
    args = ap.parse_args()
    if args.window < 2:
        print("ERROR: --window must be >= 2", file=sys.stderr)
        return 2
    path = Path(args.log)
    if not path.is_file():
        print(f"ERROR: tool-log not found: {path}", file=sys.stderr)
        return 2
    try:
        rows = load_log(path)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    reasons = evaluate(rows, args.window)
    if args.json:
        print(json.dumps({"stop": bool(reasons), "reasons": reasons, "entries": len(rows)}, ensure_ascii=False))
    else:
        if reasons:
            print("STOP: " + "; ".join(reasons))
            print("Action: mark the hypothesis refuted (or blocked if evidence is insufficient), "
                  "review experience/ and techniques, switch hypothesis, or pause for human input.")
        else:
            print(f"CONTINUE: no three-strike stop condition in {len(rows)} tool-log entries.")
    return 3 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
