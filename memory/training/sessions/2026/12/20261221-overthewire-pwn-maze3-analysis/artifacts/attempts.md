# OverTheWire Maze level 3 — self-decrypting argv check evidence

- Target: OverTheWire Maze `maze3` (`maze.labs.overthewire.org:2225`, user `maze3`; static i386 ELF, setuid `maze4`, no canary, NX disabled, non-PIE, not stripped).
- Raw binary copy (gitignored): `memory/data/raw/train/pwn/overthewire-maze-3/maze3`.

## Static analysis

- `_start`: `pop eax; dec eax; jne fine` → with `argc==1` it prints `./level4 ev0lcmds!` and exits; `argc!=1` goes to `fine`.
- `fine`: `pop eax` (discards argv[0] pointer); `mprotect(0x8049000, 0xa3, 7)` (text RWX); then XOR-decrypts 0x38 dwords at `0x804906b` with key `0x12345678` and falls into decrypted stage.
- Decrypted stage 2 (verified by patching copy and disassembling):
  - `pop eax` (gets `argv[1]`), `cmp dword [eax], 0x1337c0de`; mismatch → `exit(1)`.
  - match → `setreuid(0x3a9c=15004, 0x3a9c)` and `execve("//bin//sh", ["//bin//sh", NULL], NULL)`.

## Exploit (H1)

- `scripts/exploit_maze3.py`: fork; child `execve(b"/maze/maze3", [b"/maze/maze3", bytes.fromhex("dec03713")], os.environ)` with stdin from a pipe; parent writes `cat /etc/maze_pass/maze4\nexit\n` to pipe.
- Since `dec03713` is little-endian `0x1337c0de`, decrypted stage spawns a shell with uid/euid 15004; shell executes `cat` and exits.

## Result & verification

- Raw output 11 bytes (10-byte password + newline); `secret_len=10`.
- `flag_sha256=45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`.
- Login as `maze4@maze.labs.overthewire.org:2225` succeeded (`uid=15004(maze4)`, `LOGIN_OK`).
- Plaintext password only in local gitignored `.private/overthewire-maze4.txt`; no plaintext in repo. Self-check only; no independent verifier.
