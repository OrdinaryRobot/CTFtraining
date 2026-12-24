# Independent verification — OverTheWire Maze level 3

- **Verifier role:** independent verifier. I did not take part in the original solve, and did not read this session directory, its scripts, or related maze experience/technique records until after I had independently solved Maze levels 2, 3, and 4.
- **Verification time:** 2026-12-22 11:07 +08:00 (2026-12-22T03:07Z).
- **Authorization / scope:** public OverTheWire Maze wargame (`maze.labs.overthewire.org:2225`) and the workspace's authorized remote lab only. No other systems were targeted.
- **Credential handling:** the level 3 password was obtained from my own independent level 2 exploitation before logging in as `maze3`. No plaintext passwords are stored in this report or in any tracked repo file.

## Target at verification time

- `/maze/maze3`: ELF 32-bit LSB executable, i386, statically linked, non-PIE, not stripped; owned by `maze4`, setuid `maze4`; 4728 bytes.
- Server SHA-256: `10402b808f3f5faaef70a2a46af3a9abb7accd3811ff7ff2bba5bac2f9c49b85` (matches the local raw copy used for analysis).
- The game host had `/proc/sys/kernel/randomize_va_space = 0`.

## Independent approach and observations

1. Logged in as `maze3` (using the password I obtained from my own level 2 solve) and analyzed `/maze/maze3` statically.
2. Disassembly:
   - `_start`: `pop eax; dec eax; jne fine`. With `argc == 1`, it writes a 20-byte message from `0x8049009` to stdout and exits.
   - `fine` (`argc != 1`): pops/discards `argv[0]`, then calls `mprotect(0x8049000, 0xa3, PROT_READ|PROT_WRITE|PROT_EXEC)` (syscall 125), then XOR-decrypts a stage with key `0x12345678` starting at `0x804906b` (loop `ecx=0x38` dwords = 224 bytes; the meaningful ciphertext is the trailing 0x38 bytes of the file, with bytes beyond EOF reading as zero and decrypting to the unreachable key pattern), and falls into the decrypted code.
3. Decrypted stage (extracted the 0x38 bytes at file offset corresponding to `0x804906b`, XORed each dword with `0x12345678`, disassembled as raw i386):
   - `pop eax` retrieves `argv[1]`;
   - `cmp dword [eax], 0x1337c0de`; mismatch exits;
   - match: `setreuid(0x3a9c, 0x3a9c)` (0x3a9c = 15004) then `execve("/bin//sh", ["/bin//sh", NULL], NULL)` (built on the stack).
4. Exploit: Python `os.execve(b"/maze/maze3", [b"/maze/maze3", bytes.fromhex("dec03713")], {})` with stdin piped from `printf '/bin/cat /etc/maze_pass/maze4\n'`; `dec03713` is little-endian `0x1337c0de` and NUL-free. Because the decrypted stage calls `setreuid(15004,15004)` before `execve`, the shell runs with real/effective uid `maze4` and does not drop privileges.
5. Output was exactly 11 bytes (10-character password + newline).

## Computed SHA-256 and match

| Item | SHA-256 |
|---|---|
| 10-character password (stripped, UTF-8) | `45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742` |
| Raw 11-byte stdout (password + newline) | `00864adeb7134e5256524a70ee94a1663d68e4064307cc57b73c7e726951ab1c` |

- Recorded `flag_sha256`: `45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`.
- **Match: YES** (recorded hash is the SHA-256 of the 10-character password without newline).

## Login verification

- Used the independently obtained 10-character password to SSH to `maze4@maze.labs.overthewire.org:2225`: succeeded with `uid=15004(maze4) gid=15004(maze4)`.
- As `maze4`, `head -c 10 /etc/maze_pass/maze4 | sha256sum` returned `45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`, confirming the credential.

## Consistency and redaction review of the original session

- `record.md`: `flag_sha256` matches my independent hash. Claims of decrypted stage behavior (`0x1337c0de` check, `setreuid(15004)`, shell exec), `raw_len=11`, `secret_len=10`, and successful maze4 login are consistent with my analysis and reproduction.
- `scripts/exploit_maze3.py`: forks, execs `/maze/maze3` with `argv[1]=bytes.fromhex("dec03713")`, pipes `cat /etc/maze_pass/maze4\nexit\n` to stdin, and waits. I re-ran this script (after independent solving) as `maze3` on the game server: it produced 11 bytes whose stripped SHA-256 is `45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`, matching the record.
- `artifacts/attempts.md`: static analysis and exploit description are consistent with the binary and my observations.
- `tool-log.jsonl`: valid JSONL (3 lines); every line parses with the required fields (`ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`), `outcome=success`, `redacted=true`.
- **Non-material notes:**
  - The record/attempts prose writes the exec string as `"//bin//sh"`; from the disassembly the actual stack string constructed is `"/bin//sh"`. Both refer to the same shell path in effect; purely a prose typo.
  - The record says the XOR loop decrypts "0x38 dwords"; that matches the loop count (`ecx=0x38`), while the meaningful encrypted file payload is 0x38 bytes (the remaining iterations decrypt zero-filled bytes beyond EOF). Non-material wording.
  - `tool-log.jsonl` step 3 timestamp `2026-12-21T10:44:45.587Z` (= 18:44:45.587 +08:00) is ~0.6 s after `ended_at: 2026-12-21T18:44:45+08:00`. Timestamp rounding/ordering noise only.
- **Redaction:** hash-based scan for the verified 10-character alphanumeric secrets of maze3/maze4/maze5 across all 1012 tracked and untracked non-ignored candidate files found **no plaintext secret hits**. `.private/` and `/memory/data/raw/` are confirmed gitignored; plaintext credentials live only there.

## Limitations

- The original script was re-run only after my independent solve; I did not reproduce the original agent's exact wrapper/tool invocation outside the provided script.
- Verification was performed against the live game-server binary at verification time; the server SHA-256 matched the local raw copy.
- The redaction scan is hash/token-based for the three 10-character alphanumeric passwords over the current working tree (tracked + untracked non-ignored files); it does not cover git history, gitignored files, or encoded/partial representations.
