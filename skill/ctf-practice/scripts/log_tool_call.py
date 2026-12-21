#!/usr/bin/env python3
"""Append one schema-valid tool-log JSONL row to a CTF training session log.

Only stdlib. Never includes secrets by itself; callers must redact summaries.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

OUTCOMES = {"success", "no_result", "error", "timeout", "skipped"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def next_step(path: Path) -> int:
    if not path.exists():
        return 1
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip()) + 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log", required=True, help="path to session tool-log.jsonl")
    ap.add_argument("--tool", required=True)
    ap.add_argument("--purpose", required=True)
    ap.add_argument("--outcome", required=True, choices=sorted(OUTCOMES))
    ap.add_argument("--hypothesis-id", required=True)
    ap.add_argument("--command", default="")
    ap.add_argument("--input-summary", default="")
    ap.add_argument("--output-summary", default="")
    ap.add_argument("--duration-ms", type=int, default=None)
    ap.add_argument("--exit-code", type=int, default=None)
    ap.add_argument("--artifact", default="")
    ap.add_argument("--payload-class", default="")
    ap.add_argument("--info-gain", choices=["true", "false"], default="")
    ap.add_argument("--record-type", default="setup", choices=["setup", "research", "attempt", "other"])
    args = ap.parse_args()

    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    row = {
        "ts": utc_now(),
        "step": next_step(log_path),
        "tool": args.tool,
        "purpose": args.purpose,
        "outcome": args.outcome,
        "hypothesis_id": args.hypothesis_id,
        "redacted": True,
        "record_type": args.record_type,
    }
    if args.command:
        row["command"] = args.command
    if args.input_summary:
        row["input_summary"] = args.input_summary
    if args.output_summary:
        row["output_summary"] = args.output_summary
    if args.duration_ms is not None:
        row["duration_ms"] = args.duration_ms
    if args.exit_code is not None:
        row["exit_code"] = args.exit_code
    if args.artifact:
        row["artifact"] = args.artifact
    if args.payload_class:
        row["payload_class"] = args.payload_class
    if args.info_gain:
        row["info_gain"] = args.info_gain == "true"

    with log_path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"appended step {row['step']} to {log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
