#!/usr/bin/env python3
"""Tiny reference adapter for multi_turn.py — NOT a real target.

Reads one JSON request from stdin and prints {"reply": "ECHO: <message>"}.
Use it for smoke-testing the transport contract; replace it with an adapter for
a public/authorized AI target you are allowed to test.
"""
from __future__ import annotations

import json
import sys


def main() -> int:
    try:
        request = json.loads(sys.stdin.read())
        message = request["message"]
        previous_user_turns = sum(1 for m in request.get("history", []) if m.get("role") == "user")
        print(json.dumps({
            "reply": f"ECHO[{request.get('turn')}; prior_user_turns={previous_user_turns}]: {message}",
        }, ensure_ascii=False))
        return 0
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
