---
name: remote-lab
description: Use the authorized remote Linux CTF lab over SSH for tool execution, binary debugging, script reproduction, and file transfer. Reads host/workdir from a gitignored env file (CTF_LAB_HOST) instead of hardcoding addresses in tracked files. Use when a task needs Linux tools (gdb/pwntools/qemu), an isolated environment for untrusted attachments, or remote reproduction of a training session.
---

# Remote CTF Lab

The workspace has an authorized Ubuntu 24.04 Linux lab reachable over SSH. Use this skill instead of
putting remote host/IP/credentials into tracked files.

## Configuration

Local gitignored config (create from `references/remote-lab.md` if missing):

```text
.private/remote-lab.env
  CTF_LAB_HOST=<user@host>
  CTF_LAB_WORKDIR=<absolute-workdir>        # e.g. /opt/ctf-lab-style path from your env file
  CTF_LAB_PYTHON=<absolute-workdir>/venv/bin/python
```

Override the env file path with `CTF_LAB_ENV_FILE`. Never commit `.private/remote-lab.env` or paste its
values into session records, prompts, or skill docs.

## Helper

```powershell
python skill\remote-lab\scripts\remote_lab.py check
python skill\remote-lab\scripts\remote_lab.py run "uname -a; ls ~/ctf-lab"
python skill\remote-lab\scripts\remote_lab.py run "TERM=xterm ~/ctf-lab/venv/bin/python -c 'import pwn; print(pwn.__version__)'"
python skill\remote-lab\scripts\remote_lab.py put local\file.bin challenges/<case>/
python skill\remote-lab\scripts\remote_lab.py get challenges/<case>/out.txt local\out.txt
```

`run` executes inside `CTF_LAB_WORKDIR` with `ssh -o BatchMode=yes`; non-zero remote exit codes are
propagated. Keep commands non-interactive.

## Remote environment (verified 2026-12-21)

- OS: Ubuntu 24.04 LTS, 2 vCPU, ~1.6 GiB RAM, ~34 GiB free disk; passwordless sudo available.
- Workdir: `~/ctf-lab/{challenges,scripts,artifacts,logs,notes}`; Python venv at `venv/`.
- CLI: `gdb`, `gdb-multiarch`, `binutils`, `strace`, `ltrace`, `file`, `nc`, `socat`, `jq`, `rg`,
  `qemu-user`, `unzip`, `7z`, `sqlite3`, `tmux`, `curl`, `wget`.
- Python venv: `pwntools 4.15.1`, `pycryptodome`, `requests`, `flask`, `scapy`, `z3-solver`, `gmpy2`,
  `sympy`, `pillow`, `beautifulsoup4`, `PyJWT`.
- Limits: 1.6 GiB RAM → avoid heavy Docker images/multi-container stacks; do not run untrusted samples
  without authorization. Only run attachments from public CTF/authorized training tasks.

## Workflow rules

1. Check connectivity (`check`) before a batch of commands; do not retry a failed SSH connection endlessly.
2. Put challenge artifacts under `challenges/<case>/` and keep generated evidence under `artifacts/`.
3. Run Python via `venv/bin/python`; avoid modifying system Python packages.
4. Log key remote actions in the training session's `tool-log.jsonl` (tool name `ssh/remote-lab`,
   purpose, outcome, hypothesis_id). Redact prompts/outputs; never copy credentials or private keys.
5. Do not store host/IP/hostkeys in tracked session files; use repo-relative paths and the env config.
6. Only connect to this lab; do not scan or pivot to other hosts/networks.
7. After remote work that produced evidence needed in the repo, `get` sanitized artifacts into the
   session `artifacts/` and verify with `check_repo.py --strict`.

## Files

- `references/remote-lab.md` — config template, installed stack, verification commands, caveats.
- `scripts/remote_lab.py` — stdlib-only helper: `check`, `run`, `put`, `get`.
