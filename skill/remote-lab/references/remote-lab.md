# Remote Lab Reference

## Configuration template

Create `.private/remote-lab.env` locally (gitignored; never commit):

```text
CTF_LAB_HOST=<user>@<host>
CTF_LAB_WORKDIR=<absolute-workdir>
CTF_LAB_PYTHON=<absolute-workdir>/venv/bin/python
```

`skill/remote-lab/scripts/remote_lab.py` reads this file automatically (or `CTF_LAB_ENV_FILE`).
SSH uses key-based auth with `BatchMode=yes`; set up `~/.ssh/id_ed25519` / authorized_keys before use.

## Installed environment (verified 2026-12-21)

- Ubuntu 24.04.5 LTS, 2 vCPU, 1.6 GiB RAM, 40G disk (~34G free), passwordless sudo for `admin`.
- nginx 1.24 is installed and listening on :80 (default page); SSH on :22.
- `~/ctf-lab/` (on the authorized lab host):
  - `challenges/` — challenge attachments / per-case dirs
  - `scripts/` — working scripts
  - `artifacts/` — generated evidence
  - `logs/`, `notes/`
  - `venv/` — Python 3.12 venv
- APT tools: `gdb`, `gdb-multiarch`, `binutils`, `strace`, `ltrace`, `file`, `nc` (`netcat-openbsd`),
  `socat`, `jq`, `rg`, `qemu-user`, `unzip`, `7z`, `sqlite3`, `tmux`, `curl`, `wget`, `gcc/g++/make/git`.
- Python venv packages: `pwntools 4.15.1`, `pycryptodome 4.8.0`, `requests`, `flask`,
  `scapy 2.8.0`, `z3-solver 5.5.0.0`, `gmpy2 2.3.2`, `sympy`, `pillow`, `beautifulsoup4`, `PyJWT`.
- `pwntools` may print a harmless `_curses` terminfo warning over non-interactive SSH; it still works.
  Export `TERM=xterm` if the warning is noisy.

## Verification commands

```powershell
python skill\remote-lab\scripts\remote_lab.py check
python skill\remote-lab\scripts\remote_lab.py run "gdb --version | head -1; TERM=xterm ~/ctf-lab/venv/bin/pwn --version"
python skill\remote-lab\scripts\remote_lab.py run "TERM=xterm ~/ctf-lab/venv/bin/python -c 'import pwn, z3, gmpy2, scapy; print(\"ok\")'"
```

## Shared team hub

The same server hosts the team skill hub at `/srv/ctf-collab/` (bare repo `repos/skill.git`,
live mirror `skill/`, shared `challenges/notes/artifacts`). See `skill/team-sync/SKILL.md` and
`/srv/ctf-collab/README.md` on the server.

## Caveats

- Only 1.6 GiB RAM: avoid Docker-heavy images, parallel compiles, or memory-hungry fuzzing; clean up
  large files in `challenges/` and `artifacts/` when done.
- No Docker installed by default; prefer venv/Python/apt tools.
- Keep the remote host address and any tokens out of tracked files and public writeups; session records
  should refer to "authorized remote lab" and keep raw artifacts gitignored.
- This lab is for public CTF challenges and authorized training only; do not scan/pivot to other hosts.
- Prefer staging files in `challenges/<case>/` via `put` and pulling sanitized results via `get`.
