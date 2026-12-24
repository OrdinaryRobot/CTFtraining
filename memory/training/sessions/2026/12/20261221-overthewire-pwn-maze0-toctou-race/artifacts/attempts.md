# OverTheWire Maze level 0 — TOCTOU exploit evidence

- Target: `maze.labs.overthewire.org:2225`, user `maze0` (official public wargame; starting credentials published on https://overthewire.org/wargames/maze/).
- Binary: `/maze/maze0`, setuid `maze1`, ELF i386, non-PIE, Canary, NX, debug info. Local copy (gitignored): `memory/data/raw/train/pwn/overthewire-maze-0/maze0`.
- Difficulty: OverTheWire Maze 5/10 (9 levels, Linux/x86); internal D4.

## Static analysis (key logic)

- `access("/tmp/128ecf542a35ac5270a87dc740918404", R_OK)` — checks with real UID (maze0).
- On success: `setresuid(geteuid(), geteuid(), geteuid())` (becomes maze1), then `open(path, O_RDONLY)`, `read(fd, buf, 0x13)`, `write(1, buf, 0x13)`.
- The fixed temp path initially does not exist; `/etc/maze_pass/maze1` is mode 0400 owned by maze1 (not readable by maze0).
- Baseline: running `/maze/maze0` with no file prints nothing (RC 0). A plain file created by maze0 would only make it echo our own content.

## Exploit (H2)

- `scripts/exploit_maze0.py` runs on the game server as maze0. Two racer threads repeatedly toggle the path:
  1. create an empty mode-0644 regular file (so `access(R_OK)` succeeds as maze0),
  2. unlink and replace with a symlink to `/etc/maze_pass/maze1`.
- Main loop repeatedly invokes `/maze/maze0`; if `open()` happens while the path is the symlink (after `setresuid` to maze1), the program reads the password and writes 0x13 bytes (password + NUL padding).
- Script trims trailing NUL/whitespace, prints only length and SHA-256.

## Result

- `FOUND_AT_TRY=247`, `secret_len=10`.
- `flag_sha256=fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`
- Verification: logging in as `maze1@maze.labs.overthewire.org:2225` with the captured password succeeded (`uid=15001(maze1)`, `LOGIN_OK`).
- Plaintext password kept only in local gitignored `.private/overthewire-maze1.txt`; not in repository. Self-check only; no independent verifier.
