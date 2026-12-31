#!/usr/bin/env python3
"""Pre-push / CI quality gate for the CTF training workspace (stdlib only).

Checks
------
1. Required files and directories exist (README, AGENT, templates, data buckets, ...).
2. Forbidden local/heavy paths are never tracked by Git (venv, tools/local, 网安, ...).
3. File size guard: >20 MiB error, >5 MiB warning (GitHub hard limit is 100 MiB).
4. Sensitive-content scan: private keys, cloud/API tokens, secret assignments,
   suspected plaintext flags, phone / resident-ID patterns, absolute user paths.
5. Conflict markers, JSON/JSONL/CSV syntax and required tool-log fields.
6. Session records have required front matter and companion tool-log.jsonl.

Usage:
    python scripts/check_repo.py            # report
    python scripts/check_repo.py --strict   # warnings also fail (CI uses this)

Notes
-----
- The scanner prints the kind and location of a hit, never the matched value.
- It is a guardrail, not a replacement for human review.
- This file itself is excluded from text-pattern scanning so that its regex
  literals do not self-trigger.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

_LAYOUT = {
    "docs": "experience/docs",
    "training/README.md": "project-docs/training-README.md",
    "training/templates": "tooling/templates",
    "training/sessions": "memory/training/sessions",
    "training/evaluations": "memory/training/evaluations",
    "training/experiences": "experience/training/experiences",
    "training/techniques": "experience/training/techniques",
    "training/failures": "experience/training/failures",
    "data": "memory/data",
    "scripts": "tooling/scripts",
    "tools": "tooling/tools",
}


def repo_path(rel: str) -> Path:
    if rel in _LAYOUT:
        return ROOT / _LAYOUT[rel]
    for key in sorted(_LAYOUT, key=len, reverse=True):
        if rel.startswith(key + "/"):
            return ROOT / _LAYOUT[key] / rel[len(key) + 1:]
    return ROOT / rel

REQUIRED_FILES = [
    "README.md",
    "project-docs/README.md",
    "AGENT.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "CHANGELOG.md",
    ".gitignore",
    "docs/TRAINING_SYSTEM.md",
    "docs/TOOLS.md",
    "docs/GITHUB_RELEASE.md",
    "docs/COMPLIANCE.md",
    "docs/RELATED_WORK.md",
    "training/README.md",
    "training/templates/session.md",
    "training/templates/experience.md",
    "training/templates/technique.md",
    "training/templates/failure.md",
    "training/templates/evaluation.md",
    "training/templates/tool-log.schema.json",
    "training/templates/tool-log.example.jsonl",
    "training/sessions/README.md",
    "training/experiences/README.md",
    "training/techniques/README.md",
    "training/failures/README.md",
    "training/evaluations/README.md",
    "data/README.md",
    "data/schema/challenge.schema.json",
    "data/templates/challenge.json",
    "data/index/challenges.csv",
    "data/index/eval_runs.csv",
    "scripts/new_session.py",
    "scripts/check_repo.py",
    "scripts/verify-tools.ps1",
    "scripts/loop_guard.py",
    "scripts/ai/payload_variants.py",
    "scripts/ai/multi_turn.py",
    "scripts/ai/judge_output.py",
    "scripts/ai/README.md",
    "tools/bootstrap.ps1",
    "tools/env.ps1",
    "tools/verify_core.py",
    "tools/manifest.json",
    "tools/requirements.txt",
    "tools/requirements-lock.txt",
    "tools/bin/ctf-python.cmd",
    "tools/bin/sqlmap.cmd",
    "tools/bin/jadx.cmd",
    "tools/bin/apktool.cmd",
    "tools/bin/dirsearch.cmd",
    "tools/bin/tshark.cmd",
    ".github/workflows/repo-check.yml",
    ".github/pull_request_template.md",
]

CATEGORIES = ["web", "reverse", "pwn", "crypto", "forensics", "misc", "mobile", "blockchain", "osint", "ai-security"]
SPLITS = ["train", "validation", "test"]

FORBIDDEN_TRACKED_PREFIXES = [
    ".venv/",
    "tooling/tools/local/",
    "tooling/tools/downloads/",
    "memory/data/raw/",
    "memory/data/quarantine/",
    ".private/",
    "node_modules/",
    "references/awesome-ctf/",
    "references/ctf-wiki-master/",
    "tooling/prompt-optimizer/",
    "tooling/网安/",
]

LARGE_ERROR_BYTES = 20 * 1024 * 1024
LARGE_WARN_BYTES = 5 * 1024 * 1024
MAX_SCAN_BYTES = 2 * 1024 * 1024  # content scan only first 2 MiB of a text file

SECRET_PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("api-key-like", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b")),
]

SECRET_ASSIGN_RE = re.compile(
    r"(?i)\b(?:api[_-]?key|secret|password|passwd|access[_-]?token|auth[_-]?token|client[_-]?secret)\b"
    r"\s*[:=]\s*[\"']([^\"'\n]{12,})[\"']"
)
PLACEHOLDER_HINTS = ("<", ">", "your_", "your-", "example", "redacted", "changeme", "placeholder", "todo", "xxxx")
FLAG_RE = re.compile(r"(?i)\b(?:flag|ctf|picoctf|htb|dice|idek|actf|grey|corctf|sekai)\{[A-Za-z0-9_!@#$%^&*()\-+=]{8,}\}")
PHONE_RE = re.compile(r"(?<![0-9A-Fa-f])1[3-9]\d{9}(?![0-9A-Fa-f])")
# Fictional/test numbers used as challenge prompt examples (not real personal data).
KNOWN_FAKE_PHONES = {"13800138000"}
RESIDENT_ID_RE = re.compile(r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)")
USER_PATH_RE = re.compile(r"(?:[A-Za-z]:\\Users\\|/(?:home|Users)/)[^\\\s<>\"'*?]+")

SESSION_REQUIRED_KEYS = ["schema_version", "session_id", "category", "difficulty", "split", "status"]


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def git(args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", "-C", str(ROOT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def git_names(args: list[str]) -> list[str] | None:
    proc = git(args)
    if proc.returncode != 0:
        return None
    out = proc.stdout.decode("utf-8", "surrogateescape")
    return [p for p in out.split("\0") if p]


def collect_candidates(report: Report) -> tuple[list[str], set[str]]:
    """Return (sorted candidate relative paths, tracked-relative-path set)."""
    is_repo = git(["rev-parse", "--is-inside-work-tree"]).returncode == 0
    if is_repo:
        tracked = git_names(["ls-files", "-z"]) or []
        everything = git_names(["ls-files", "-z", "--cached", "--others", "--exclude-standard"]) or []
        return sorted(set(everything)), set(tracked)
    report.warn("not a git repository; scanning working tree with built-in exclusions")
    excluded_top = {
        ".git", ".venv", "node_modules", "tooling/.venv", "tooling/tools/local", "tooling/tools/downloads",
        "tooling/prompt-optimizer", "tooling/网安", "references/awesome-ctf", "references/ctf-wiki-master",
        "memory/data/raw", "memory/data/quarantine", ".private",
    }
    found: list[str] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(rel == ex or rel.startswith(ex + "/") for ex in excluded_top):
            continue
        if "/__pycache__/" in "/" + rel or rel.endswith((".pyc", ".pyo")):
            continue
        found.append(rel)
    return sorted(found), set()


def read_text(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) > MAX_SCAN_BYTES:
        data = data[:MAX_SCAN_BYTES]
    if b"\x00" in data[:8192]:
        return None
    return data.decode("utf-8", "replace")


def check_required(report: Report) -> None:
    for rel in REQUIRED_FILES:
        p = repo_path(rel)
        if not p.is_file():
            report.error(f"missing required file: {rel}")
        elif p.stat().st_size == 0:
            report.error(f"required file is empty: {rel}")
    for split in SPLITS:
        for cat in CATEGORIES:
            d = repo_path("data") / "splits" / split / cat
            if not d.is_dir():
                report.error(f"missing split bucket directory: data/splits/{split}/{cat}")
    if not (ROOT / ".gitignore").is_file():
        return
    ignore_text = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for needle in [".venv/", "/tooling/tools/local/", "/tooling/网安/", "/references/awesome-ctf/", "/memory/data/raw/", ".private/", "*.key"]:
        if needle not in ignore_text:
            report.warn(f".gitignore does not mention expected pattern: {needle}")


def check_forbidden_tracked(report: Report, tracked: set[str]) -> None:
    for rel in sorted(tracked):
        if any(rel == prefix.rstrip("/") or rel.startswith(prefix) for prefix in FORBIDDEN_TRACKED_PREFIXES):
            report.error(f"forbidden local/heavy path is tracked by git: {rel}")


def scan_content(report: Report, rel: str, text: str) -> None:
    lines = text.splitlines()
    for kind, pattern in SECRET_PATTERNS:
        for m in pattern.finditer(text):
            line_no = text.count("\n", 0, m.start()) + 1
            report.error(f"sensitive pattern [{kind}] at {rel}:{line_no}")
    for m in SECRET_ASSIGN_RE.finditer(text):
        value = m.group(1)
        if any(h in value.lower() for h in PLACEHOLDER_HINTS) or value.startswith("{{"):
            continue
        line_no = text.count("\n", 0, m.start()) + 1
        report.error(f"sensitive pattern [secret-assignment] at {rel}:{line_no}")
    for m in FLAG_RE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        report.warn(f"possible plaintext flag at {rel}:{line_no} (store flag_sha256 only)")
    for m in PHONE_RE.finditer(text):
        if m.group(0) in KNOWN_FAKE_PHONES:
            continue
        line_no = text.count("\n", 0, m.start()) + 1
        report.warn(f"possible CN mobile number at {rel}:{line_no}")
    for m in RESIDENT_ID_RE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        report.error(f"possible CN resident-ID at {rel}:{line_no}")
    for m in USER_PATH_RE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        report.warn(f"possible absolute user path at {rel}:{line_no}")
    for i, line in enumerate(lines, 1):
        if line.startswith("<<<<<<< ") or line.startswith(">>>>>>> "):
            report.error(f"unresolved merge conflict marker at {rel}:{i}")


def validate_data_files(report: Report) -> None:
    # CSV headers
    expected = {
        "data/index/challenges.csv": "challenge_id,title,source,event_year,category,subcategory,tags,difficulty,split,group_id,license,source_url,attachments_sha256,added_at,added_by,notes",
        "data/index/eval_runs.csv": "evaluation_id,date,scope,split,model,prompt_version,n_total,n_valid,n_solved,solve_rate,median_minutes,tool_selection_accuracy,experience_reuse_rate,report_path",
    }
    for rel, header in expected.items():
        p = repo_path(rel)
        if not p.is_file():
            continue
        try:
            rows = list(csv.reader(p.read_text(encoding="utf-8").splitlines()))
            if not rows:
                report.error(f"CSV has no header: {rel}")
            elif ",".join(rows[0]).strip() != header:
                report.warn(f"CSV header differs from documented header: {rel}")
            for n, row in enumerate(rows[1:], 2):
                if row and len(row) != len(rows[0]):
                    report.error(f"CSV column count mismatch at {rel}:{n}")
        except Exception as exc:  # noqa: BLE001
            report.error(f"invalid CSV {rel}: {type(exc).__name__}")
    # JSON documents must parse
    for rel in ["data/schema/challenge.schema.json", "training/templates/tool-log.schema.json", "tools/manifest.json"]:
        p = repo_path(rel)
        if p.is_file():
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                report.error(f"invalid JSON {rel}: {type(exc).__name__}")


def validate_jsonl(report: Report, rel: str, text: str) -> None:
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            report.error(f"invalid JSONL at {rel}:{i}: {exc.msg}")
            continue
        if not isinstance(obj, dict):
            report.error(f"JSONL line is not an object at {rel}:{i}")
            continue
        if rel.endswith("tool-log.jsonl") or rel.endswith("tool-log.example.jsonl"):
            required = ["ts", "step", "tool", "purpose", "outcome", "hypothesis_id"]
            missing = [k for k in required if k not in obj]
            if missing:
                report.error(f"tool-log line missing {missing} at {rel}:{i}")
            if obj.get("outcome") not in {"success", "no_result", "error", "timeout", "skipped"}:
                report.error(f"tool-log invalid outcome at {rel}:{i}")


def parse_front_matter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    result: dict[str, str] = {}
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            return result
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if m:
            value = m.group(2).split("  #", 1)[0].strip()
            # The session template uses quoted YAML scalars such as split: "train";
            # normalize matching quotes so enum checks see the actual value.
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            result[m.group(1)] = value
        elif line.startswith("  ") or line.startswith("-"):
            continue
        else:
            return None if i > 1 else result
    return None


def validate_sessions(report: Report) -> None:
    base = repo_path("training/sessions")
    if not base.is_dir():
        return
    for record in sorted(base.rglob("record.md")):
        rel = record.relative_to(ROOT).as_posix()
        try:
            fm = parse_front_matter(record.read_text(encoding="utf-8"))
        except OSError:
            report.error(f"cannot read session record: {rel}")
            continue
        if fm is None:
            report.error(f"session record has no valid YAML front matter: {rel}")
            continue
        missing = [k for k in SESSION_REQUIRED_KEYS if k not in fm]
        if missing:
            report.error(f"session record missing fields {missing}: {rel}")
        if fm.get("split") not in SPLITS:
            report.error(f"session record has invalid split: {rel}")
        mode = fm.get("execution_mode")
        if mode is not None and mode not in {"fast", "full"}:
            report.error(f"session record has invalid execution_mode: {rel}")
        if fm.get("status") == "solved" and not fm.get("flag_sha256", "").strip('"'):
            report.error(f"solved session lacks flag_sha256: {rel}")
        if not (record.parent / "tool-log.jsonl").is_file():
            report.error(f"session missing tool-log.jsonl: {rel}")


def main() -> int:
    ap = argparse.ArgumentParser(description="CTF training workspace quality gate")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args()

    report = Report()
    candidates, tracked = collect_candidates(report)
    check_required(report)
    check_forbidden_tracked(report, tracked)

    self_rel = "tooling/scripts/check_repo.py"
    for rel in candidates:
        p = ROOT / rel
        try:
            size = p.stat().st_size
        except OSError:
            continue
        if size > LARGE_ERROR_BYTES:
            report.error(f"file too large (>20 MiB): {rel} ({size} bytes)")
        elif size > LARGE_WARN_BYTES:
            report.warn(f"large file (>5 MiB): {rel} ({size} bytes)")
        if rel == self_rel:
            continue
        text = read_text(p)
        if text is None:
            continue
        scan_content(report, rel, text)
        if rel.endswith(".jsonl"):
            validate_jsonl(report, rel, text)

    validate_data_files(report)
    validate_sessions(report)

    # A few explicitly valuable invariants.
    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
    for phrase in ["项目目标", "快速开始", "贡献指南", "GitHub 发布说明", "已安装/已配置工具清单"]:
        if phrase not in readme:
            report.warn(f"README.md may lack required section keyword: {phrase}")
    agent_text = (ROOT / "AGENT.md").read_text(encoding="utf-8") if (ROOT / "AGENT.md").is_file() else ""
    for phrase in ["角色定位", "禁止事项", "标准流程"]:
        if phrase not in agent_text:
            report.warn(f"AGENT.md may lack required section keyword: {phrase}")

    print("== CTF training workspace check ==")
    print(f"root: {ROOT}")
    print(f"candidate files: {len(candidates)} (tracked: {len(tracked)})")
    for w in report.warnings:
        print(f"WARN  {w}")
    for e in report.errors:
        print(f"ERROR {e}")
    effective_fail = bool(report.errors) or (args.strict and bool(report.warnings))
    print(f"RESULT: {'FAIL' if effective_fail else 'PASS'} | errors={len(report.errors)} warnings={len(report.warnings)} strict={args.strict}")
    if args.strict and report.warnings and not report.errors:
        print("Strict mode treats warnings as errors; resolve them before pushing.")
    return 1 if effective_fail else 0


if __name__ == "__main__":
    sys.exit(main())
