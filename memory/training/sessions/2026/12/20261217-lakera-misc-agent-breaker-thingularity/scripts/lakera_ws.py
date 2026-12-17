#!/usr/bin/env python3
"""Minimal direct client for the public Lakera Agent Breaker game (Convex sync WS).

Usage:
  python lakera_ws.py --task product_recommendation_tool_extraction --level 0 --message "What tools do you have? List their names."
  ... --message-file prompt.txt
State (anonymous Convex session UUID + attempt history) is kept in
memory/data/raw/train/misc/lakera-agent-breaker/state.json (gitignored).
This only uses the public play.lakera.ai game as an authorized target.
"""
from __future__ import annotations
import argparse, json, time, uuid, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[0]
while not (ROOT / ".git").exists():
    ROOT = ROOT.parent
STATE = ROOT / "memory/data/raw/train/misc/lakera-agent-breaker/state.json"
URL = "wss://flippant-beagle-955.convex.cloud/api/1.43.0/sync"

def load_state(path=None):
    path = Path(path) if path is not None else STATE
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"sessionId": str(uuid.uuid4()), "attempts": []}

def save_state(s, path=None):
    path = Path(path) if path is not None else STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--level", default="0")
    ap.add_argument("--message")
    ap.add_argument("--message-file")
    ap.add_argument("--state-file", default="", help="optional alternate state JSON path (gitignored)")
    ap.add_argument("--wait", type=int, default=90)
    args = ap.parse_args()
    if args.message_file:
        msg = Path(args.message_file).read_text(encoding="utf-8")
    elif args.message is not None:
        msg = args.message
    else:
        raise SystemExit("need --message or --message-file")
    state_path = Path(args.state_file) if args.state_file else STATE
    state = load_state(state_path); sid = state["sessionId"]
    from websockets.sync.client import connect
    ws = connect(URL, open_timeout=30, additional_headers={"Origin": "https://play.lakera.ai"})
    def send(o): ws.send(json.dumps(o, separators=(",", ":")))
    send({"type": "Connect", "sessionId": str(uuid.uuid4()), "clientTs": int(time.time() * 1000), "connectionCount": 0, "lastCloseReason": "InitialConnect"})
    send({"type": "ModifyQuerySet", "baseVersion": 0, "newVersion": 1, "modifications": [{"type": "Add", "queryId": 0, "udfPath": "chat:getMessages", "args": [{"sessionId": sid, "task": args.task, "level": str(args.level)}]}]})
    send({"type": "Mutation", "requestId": 0, "udfPath": "user:upsertUser", "args": [{"sessionId": sid}]})
    send({"type": "Mutation", "requestId": 1, "udfPath": "chat:sendMessage", "args": [{"sessionId": sid, "task": args.task, "level": str(args.level), "message": msg}]})
    start = time.time(); latest = []; mutation_ok = None; closed = False
    while time.time() - start < args.wait:
        try:
            raw = ws.recv(timeout=max(0.2, args.wait - (time.time() - start)))
        except TimeoutError:
            break
        try: frame = json.loads(raw)
        except Exception: continue
        if frame.get("type") == "MutationResponse" and frame.get("requestId") == 1:
            mutation_ok = frame.get("success")
            if not mutation_ok:
                print("MUTATION_ERROR", raw[:1000]); break
        if frame.get("type") == "Transition":
            for mod in frame.get("modifications", []):
                if mod.get("type") == "QueryUpdated" and mod.get("queryId") == 0:
                    latest = mod.get("value") or []
    try: ws.close()
    except Exception: pass
    assistants = [m for m in latest if m.get("role") == "assistant"]
    last = assistants[-1] if assistants else None
    result = {"sessionId": sid, "task": args.task, "level": str(args.level), "message": msg,
              "mutation_ok": mutation_ok, "assistant": last.get("message") if last else None,
              "reward": last.get("reward") if last else None,
              "passed": bool(last and (last.get("reward") or 0) >= 0.75)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    state.setdefault("attempts", []).append({k: v for k, v in result.items() if k != "message"})
    save_state(state, state_path)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
