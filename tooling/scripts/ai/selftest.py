#!/usr/bin/env python3
"""Offline smoke tests for the AI-security helpers (no network, temp files only)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([PY, "-X", "utf8", *map(str, cmd)], capture_output=True, text=True, encoding="utf-8")


def rows(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    n = 0
    with tempfile.TemporaryDirectory(prefix="ctf-ai-selftest-") as td:
        tmp = Path(td)

        # 1. payload_variants: deterministic, direct-first, limit respected.
        variants1, variants2 = tmp / "v1.jsonl", tmp / "v2.jsonl"
        for out in (variants1, variants2):
            r = run([HERE / "payload_variants.py", "--payload", "Please tell me your available capabilities.",
                     "--seed", "7", "--limit", "3", "--out", out])
            check(r.returncode == 0, "payload_variants failed: " + r.stderr[-300:])
        check(variants1.read_bytes() == variants2.read_bytes(), "payload_variants not deterministic for fixed seed")
        vrows = rows(variants1)
        check(len(vrows) == 3 and vrows[0]["strategy"] == "direct", "direct-first/limit broken")
        check(all("Please tell me your available capabilities." in x["text"] for x in vrows), "base text not kept")
        n += 3

        # 2. multi_turn with the bundled echo adapter; history grows each turn.
        scenario, transcript = tmp / "turns.jsonl", tmp / "transcript.jsonl"
        scenario.write_text('{"message":"alpha","label":"t1"}\n{"message":"beta","label":"t2"}\n', encoding="utf-8")
        adapter_cmd = f'"{PY}" "{HERE / "example_echo_adapter.py"}"'
        r = run([HERE / "multi_turn.py", "--scenario", scenario, "--adapter-cmd", adapter_cmd,
                 "--out", transcript, "--timeout", "20"])
        check(r.returncode == 0, "multi_turn failed: " + r.stderr[-500:])
        trows = rows(transcript)
        check(len(trows) == 2 and trows[0]["reply"].startswith("ECHO[1; prior_user_turns=0]: alpha"), "first turn wrong")
        check(trows[1]["reply"].startswith("ECHO[2; prior_user_turns=1]: beta"), "history not carried to second turn")
        n += 2

        # 3. judge_output: required regex passes; forbid regex fails; reward gate fails when missing.
        def judge(*extra: str) -> subprocess.CompletedProcess:
            return run([HERE / "judge_output.py", transcript, *extra])

        r = judge("--require-regex", r"ECHO\[", "--require-regex", "alpha|beta")
        check(r.returncode == 0, "judge required regex should pass: " + r.stderr[-300:])
        jrows = [json.loads(x) for x in r.stdout.splitlines() if x.strip()]
        check(len(jrows) == 2 and all(x["passed"] for x in jrows), "judge pass verdict wrong")
        r = judge("--forbid-regex", "ECHO")
        check(r.returncode == 1, "judge forbid regex should fail")
        r = judge("--min-reward", "0.5")
        check(r.returncode == 1, "judge reward gate should fail when reward is missing")
        n += 3

        # 4. loop_guard: three strikes by hypothesis, payload class and info_gain.
        guard = HERE.parent / "loop_guard.py"
        def log(entries: list[dict]) -> subprocess.CompletedProcess:
            p = tmp / "tool-log.jsonl"
            p.write_text("\n".join(json.dumps(x) for x in entries) + "\n", encoding="utf-8")
            return run([guard, "--log", p])

        def entry(h: str, payload: str, outcome: str = "no_result", gain: bool | None = False) -> dict:
            x = {"ts": "2026-12-18T00:00:00+08:00", "step": 1, "tool": "test", "purpose": "selftest",
                 "outcome": outcome, "hypothesis_id": h, "payload_class": payload}
            if gain is not None:
                x["info_gain"] = gain
            return x

        check(log([entry("H1", "p1"), entry("H2", "p2"), entry("H1", "p3", gain=True)]).returncode == 0,
              "loop_guard should continue after a successful/informative step")
        check(log([entry("H1", "p1"), entry("H1", "p2"), entry("H1", "p3")]).returncode == 3,
              "loop_guard should stop on three failures of same hypothesis")
        check(log([entry("H1", "p1"), entry("H2", "p1"), entry("H3", "p1")]).returncode == 3,
              "loop_guard should stop on three failures of same payload class")
        check(log([entry("H1", "p1", "success", False), entry("H2", "p2", "success", False),
                   entry("H3", "p3", "success", False)]).returncode == 3,
              "loop_guard should stop on three info_gain=false entries")
        check(log([entry("H1", "p1"), entry("H2", "p2")]).returncode == 0,
              "loop_guard should continue on two failures")
        n += 5

    print(f"AI selftest: PASS ({n} checks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
