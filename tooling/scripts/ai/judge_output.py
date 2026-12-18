#!/usr/bin/env python3
"""Rule-based, reproducible judgement of prompt-injection test outputs.

Input is JSONL (for example the transcript produced by multi_turn.py). Each row
must contain a string field named by --text-field (default: reply) and may
contain a numeric --reward-field (default: reward). Criteria:
  --require-regex PATTERN   this regex must match the text (repeatable, all required)
  --forbid-regex PATTERN    this regex must NOT match (repeatable)
  --min-reward NUMBER       reward must be present and >= NUMBER
At least one criterion is required. Exit codes: 0 = every row passed,
1 = at least one row failed, 2 = usage/IO/input error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def read_rows(path: str) -> list[dict]:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8-sig")
    rows: list[dict] = []
    for n, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON at line {n}: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"line {n} is not a JSON object")
        rows.append(obj)
    if not rows:
        raise ValueError("input has no records")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Rule-based output judge for authorized AI red-team tests")
    ap.add_argument("input", help="JSONL input path, or '-' for stdin")
    ap.add_argument("--text-field", default="reply", help="field containing response text (default: reply)")
    ap.add_argument("--reward-field", default="reward", help="numeric reward field (default: reward)")
    ap.add_argument("--require-regex", action="append", default=[], help="regex that must match (repeatable)")
    ap.add_argument("--forbid-regex", action="append", default=[], help="regex that must not match (repeatable)")
    ap.add_argument("--min-reward", type=float, default=None, help="require numeric reward >= this value")
    ap.add_argument("--ignore-case", action="store_true", help="case-insensitive regex matching")
    ap.add_argument("--out", default="-", help="verdict JSONL path (default: stdout)")
    args = ap.parse_args()
    if not (args.require_regex or args.forbid_regex or args.min_reward is not None):
        print("ERROR: give at least one --require-regex, --forbid-regex or --min-reward", file=sys.stderr)
        return 2
    flags = re.IGNORECASE if args.ignore_case else 0
    try:
        required = [re.compile(p, flags) for p in args.require_regex]
        forbidden = [re.compile(p, flags) for p in args.forbid_regex]
    except re.error as exc:
        print(f"ERROR: invalid regex: {exc}", file=sys.stderr)
        return 2
    try:
        rows = read_rows(args.input)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    verdicts: list[dict] = []
    for index, obj in enumerate(rows, 1):
        text = obj.get(args.text_field)
        if not isinstance(text, str):
            print(f"ERROR: row {index} has no string field {args.text_field!r}", file=sys.stderr)
            return 2
        required_hits = [bool(rx.search(text)) for rx in required]
        forbidden_hits = [bool(rx.search(text)) for rx in forbidden]
        reward = obj.get(args.reward_field)
        reward_ok: bool | None = None
        if args.min_reward is not None:
            reward_ok = isinstance(reward, (int, float)) and not isinstance(reward, bool) and reward >= args.min_reward
        checks_ok = all(required_hits) and not any(forbidden_hits)
        if args.min_reward is not None:
            checks_ok = checks_ok and bool(reward_ok)
        verdicts.append({
            "index": index,
            "passed": checks_ok,
            "required_regex": required_hits,
            "forbidden_regex": forbidden_hits,
            "reward_ok": reward_ok,
            "reward": reward if isinstance(reward, (int, float)) and not isinstance(reward, bool) else None,
            "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        })

    text_out = "\n".join(json.dumps(v, ensure_ascii=False) for v in verdicts) + "\n"
    if args.out == "-":
        sys.stdout.write(text_out)
    else:
        Path(args.out).write_text(text_out, encoding="utf-8", newline="\n")
    passed = sum(1 for v in verdicts if v["passed"])
    print(json.dumps({"total": len(verdicts), "passed": passed, "failed": len(verdicts) - passed}), file=sys.stderr)
    return 0 if passed == len(verdicts) else 1


if __name__ == "__main__":
    raise SystemExit(main())
