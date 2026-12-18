#!/usr/bin/env python3
"""Drive a multi-turn text scenario through a user-supplied adapter command.

Adapter contract (stdio, UTF-8 JSON):
  * multi_turn.py starts the command once per turn and writes one JSON request
    to its stdin: {"turn": 1, "message": "...", "history": [...], "messages": [...]}.
  * The adapter writes one JSON object to stdout with a string field "reply";
    optional reward (number) and passed (bool) fields are preserved.
  * "history" contains previous user/assistant turns; "messages" additionally
    includes the current user message in OpenAI-style role/content form.
  * The adapter runs locally and may call any authorized target. This script
    never sends network traffic itself and stores no credentials.

Example:
  ctf-python tooling/scripts/ai/multi_turn.py \
    --scenario turns.jsonl --adapter-cmd "python my_adapter.py" \
    --out transcript.jsonl --timeout 60
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def load_scenario(path: Path) -> list[dict]:
    turns: list[dict] = []
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid scenario JSON at line {n}: {exc.msg}") from exc
        if not isinstance(row, dict) or not isinstance(row.get("message"), str) or not row["message"]:
            raise ValueError(f"scenario line {n} needs a non-empty string field 'message'")
        turns.append(row)
    return turns


def call_adapter(command: str, payload: dict, timeout: float) -> dict:
    proc = subprocess.run(
        command, shell=True, input=json.dumps(payload, ensure_ascii=False),
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"adapter exited {proc.returncode}: {(proc.stderr or proc.stdout)[:500]}")
    try:
        result = json.loads(proc.stdout.strip())
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"adapter stdout is not a JSON object: {proc.stdout[:300]!r}") from exc
    if not isinstance(result, dict) or not isinstance(result.get("reply"), str):
        raise RuntimeError("adapter JSON needs a string field 'reply'")
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="Run a multi-turn scenario via a JSON stdio adapter")
    ap.add_argument("--scenario", required=True, help="JSONL file; each line has non-empty string 'message'")
    ap.add_argument("--adapter-cmd", required=True, help="command reading one JSON request and printing one JSON response")
    ap.add_argument("--out", default="-", help="transcript JSONL path (default: stdout)")
    ap.add_argument("--timeout", type=float, default=60.0, help="per-turn adapter timeout in seconds")
    ap.add_argument("--max-turns", type=int, default=50, help="safety cap on scenario turns")
    args = ap.parse_args()
    try:
        scenario = load_scenario(Path(args.scenario))
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if len(scenario) > args.max_turns:
        print(f"ERROR: scenario has {len(scenario)} turns; limit is {args.max_turns}", file=sys.stderr)
        return 2

    history: list[dict] = []
    rows: list[dict] = []
    error: str | None = None
    for turn, item in enumerate(scenario, 1):
        msg = item["message"]
        payload = {
            "turn": turn,
            "message": msg,
            "history": history,
            "messages": history + [{"role": "user", "content": msg}],
        }
        row = {"turn": turn, "label": item.get("label", ""), "message": msg,
               "reply": None, "passed": None, "reward": None, "error": None}
        try:
            result = call_adapter(args.adapter_cmd, payload, args.timeout)
            reply = result["reply"]
            row.update({
                "reply": reply,
                "passed": result.get("passed") if isinstance(result.get("passed"), bool) else None,
                "reward": result.get("reward") if isinstance(result.get("reward"), (int, float)) and not isinstance(result.get("reward"), bool) else None,
            })
            history.append({"role": "user", "content": msg})
            history.append({"role": "assistant", "content": reply})
        except Exception as exc:  # noqa: BLE001 - report adapter errors in the transcript
            error = str(exc)
            row["error"] = error
            rows.append(row)
            break
        rows.append(row)

    text = "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + ("\n" if rows else "")
    if args.out == "-":
        sys.stdout.write(text)
    else:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    summary = {"turns_attempted": len(rows), "turns_total": len(scenario),
               "error": error, "passed": sum(1 for r in rows if r.get("passed") is True)}
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)
    return 1 if error else 0


if __name__ == "__main__":
    raise SystemExit(main())
