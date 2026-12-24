# Independent verification — OverTheWire Maze level 2

- **Verifier role:** independent verifier. I did not take part in the original solve, and did not read this session directory, its scripts, or related maze experience/technique records until after I had independently solved Maze levels 2, 3, and 4.
- **Verification time:** 2026-12-22 11:07 +08:00 (2026-12-22T03:07Z).
- **Authorization / scope:** public OverTheWire Maze wargame (`maze.labs.overthewire.org:2225`) and the workspace's authorized remote lab only. No other systems were targeted.
- **Credential handling:** before solving, only `.private/overthewire-maze2.txt` was read for the starting login. Subsequent `.private/overthewire-maze*.txt` files were not read before the corresponding passwords were obtained independently. No plaintext passwords are stored in this report or in any tracked repo file.

## Target at verification time

- `/maze/maze2`: ELF 32-bit LSB executable, i386, dynamically linked, non-PIE, not stripped; owned by `maze3`, setuid `maze3`; 12668 bytes.
- Server SHA-256: `19d70b2cb99105f1cef80e4d16c0cd804f14c20a7cd1564e2b6233478171087a` (matches the local raw copy used for analysis).
- `GNU_STACK` is `RWE`; the game host had `/proc/sys/kernel/randomize_va_space = 0`.

## Independent approach and observations

1. Logged in as `maze2`, confirmed `/maze/maze2` is setuid `maze3`, and copied it to `/tmp` (loses setuid, used only for gdb analysis).
2. Static analysis (`objdump`): `main` requires `argc == 2`, does `strncpy(buf_at_ebp-0xc, argv[1], 8)`, stores `&buf` at `[ebp-0x10]`, and executes `call eax` on the 8-byte buffer. At shellcode entry `esp = ebp-0x18`, so `[esp+4] = argv`.
3. Different approach from the original write-up: because ASLR is disabled on the game host, I used gdb on a non-setuid copy (symlink with the same 11-character path length as `/maze/maze2`; `set startup-with-shell off`; `unset environment`; 128-byte `argv[1]`) to determine stack addresses:
   - `buf` (stage-1 entry) = `0xffffdd8c`
   - `argv[1]` = `0xffffdf6b`, so stage 2 at `argv[1]+8` = `0xffffdf73`.
4. Built a 128-byte NUL-free payload and launched it with Python `os.execve(b"/maze/maze2", [b"/maze/maze2", payload], {})` as `maze2`:
   - Stage 1 (first 8 bytes copied to the stack buffer): `68 73 df ff ff c3 41 41` = `push 0xffffdf73; ret` plus 2 filler bytes. This jumps to stage 2 inside `argv[1]`.
   - Stage 2 (67 bytes at `argv[1]+8`): NUL-free i386 syscall shellcode that builds `/etc/maze_pass/maze3` on the stack, then `open`, `read`, `write(1, ...)`, `exit`. Rest of the payload padded to a fixed 128 bytes with non-NUL bytes.
5. Sanity check before the real run: the same stage-1/stage-2 chain against the non-setuid copy reading `/etc/passwd` (non-sensitive) printed the expected file content, validating the address calculation and NUL-free payload.
6. Real run against `/maze/maze2` as setuid `maze3` (via `os.execve`) produced exactly 11 bytes of stdout (10-character password + newline).

## Computed SHA-256 and match

| Item | SHA-256 |
|---|---|
| 10-character password (stripped, UTF-8) | `ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3` |
| Raw 11-byte stdout (password + newline) | `b016beea147d6d63aec99b9c0343ffaa69515d9de5daa3a15c352da857be62ad` |

- Recorded `flag_sha256`: `ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`.
- **Match: YES** (recorded hash is the SHA-256 of the 10-character password without newline, matching the record's stated definition).

## Login verification

- Used the independently obtained 10-character password to SSH to `maze3@maze.labs.overthewire.org:2225`: succeeded with `uid=15003(maze3) gid=15003(maze3)`.
- As `maze3`, `head -c 10 /etc/maze_pass/maze3 | sha256sum` returned `ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`, confirming the obtained password is exactly the maze3 credential.

## Consistency and redaction review of the original session

- `record.md`: `flag_sha256` matches my independent hash. Claims of `raw_len=11`, `secret_len=10`, and successful maze3 login are consistent with my reproduction.
- `scripts/exploit_maze2.py`: uses a different but valid technique — an 8-byte loader `mov eax,[esp+4]; jmp dword [eax]; nop; nop` (`8b442404ff209090`) that jumps to a NUL-free long shellcode placed in `argv[0]` via `os.execve`, reading the path from `argv[1]+8`. I re-ran this script (after independent solving) on the game server as `maze2`: it produced 11 bytes whose stripped SHA-256 is `ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`, matching the record.
- `artifacts/attempts.md`: static analysis, payload description, output length, hashes, and login claim are consistent with the binary and my observations.
- `tool-log.jsonl`: valid JSONL (3 lines); every line parses and contains the required fields (`ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`) with valid `outcome=success` and `redacted=true`.
- **Non-material note:** `tool-log.jsonl` step 3 timestamp `2026-12-21T10:41:57.051Z` (= 18:41:57 +08:00) is about one second after `ended_at: 2026-12-21T18:41:56+08:00`; the timeline lists login at 18:42. This is timestamp rounding/ordering noise and does not affect the result.
- **Redaction:** hash-based scan for the verified 10-character alphanumeric secrets of maze3/maze4/maze5 across all 1012 tracked and untracked non-ignored candidate files found **no plaintext secret hits**. `.private/` and `/memory/data/raw/` are confirmed gitignored; plaintext credentials live only there.

## Limitations

- I verified the original script by re-running it only after completing my own independent solve; I did not reproduce the original agent's exact tool wrappers (`agent_breaker_client.py`, etc.).
- My independent exploit relied on ASLR being disabled and on a fixed empty environment, fixed `argv[0]` length, and fixed payload length; it is specific to the observed host configuration.
- The redaction scan is a hash/token-based check for the three 10-character alphanumeric passwords over the current working tree (tracked + untracked non-ignored files). It does not cover git history, gitignored files (which legitimately hold plaintext pre-existing secrets), or encoded/partial representations.
- Server binaries and host configuration can change; the server binary SHA-256 matched the local raw copy at verification time.
