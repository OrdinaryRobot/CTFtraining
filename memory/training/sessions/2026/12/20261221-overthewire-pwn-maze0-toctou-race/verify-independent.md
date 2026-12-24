# Independent verification — OverTheWire Maze level 0 (`maze0`)

- Verifier role: independent verifier (did not take part in the original solve).
- Verification window (UTC): 2026-12-21T10:20Z – 2026-12-21T10:35Z.
- Verified record: `record.md` (sha256 `a98dfcdb6657b709b8bfa5b5271207b17ff76899c7a759924717288adfb8dd3e`), untouched by this verification.
- Target: public OverTheWire Maze wargame, `maze.labs.overthewire.org` port 2225, official public starting credentials (maze0).

## Independence

- I solved level 0 before reading any session record, attempt log, script, or local secret file.
- My exploit was written from scratch in C. It differs from the record's Python script: I used a single `renameat2(RENAME_EXCHANGE)` syscall loop for atomic path swapping and CPU affinity pinning (toggler on CPU 0, victim loop on CPU 1), while the recorded script uses Python threads with unlink/create/symlink steps.

## What I independently observed and did

1. Binary identity: fetched `/maze/maze0` from the game server; SHA-256 `91310726234ea55c9bbe7d3866b5051535db89a1c51ad0abf2da2a3c651ee8fa`, identical to the local raw copy at `memory/data/raw/train/pwn/overthewire-maze-0/maze0`. It is a setuid-maze1 i386 ELF, non-PIE, with stack canary, NX stack, debug info and symbols.
2. Static analysis (`objdump -d main`): `access("/tmp/128ecf542a35ac5270a87dc740918404", R_OK)` is checked while the real UID is maze0; on success the program calls `setresuid(geteuid(), geteuid(), geteuid())` (all IDs become maze1), then `open(path, O_RDONLY)`, `read(fd, buf, 0x13)`, `write(1, buf, 0x13)` (read return value ignored, fixed 19-byte write).
3. Target confirmation: the fixed path did not exist; `/etc/maze_pass/maze1` is mode 0400 owned by maze1 (11 bytes, i.e. 10-byte secret plus newline), unreadable as maze0.
4. Independent exploit: created a 19-byte decoy regular file at the fixed path and a symlink to `/etc/maze_pass/maze1` in a private directory under `/tmp`; a toggler process continuously exchanged the two with `renameat2(RENAME_EXCHANGE)`; the victim loop forked/exec'd `/maze/maze0` and captured its 19-byte output. On the first victim attempt the output was not the decoy; stripping NUL padding yielded a 10-byte candidate.
5. Independent SHA-256 (UTF-8, trimmed 10 bytes):
   `fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`
6. Login verification: logged in to `maze1@maze.labs.overthewire.org:2225` with the candidate; `id` returned `uid=15001(maze1) gid=15001(maze1)`. As maze1, read `/etc/maze_pass/maze1` and hashed its first 10 bytes: same SHA-256 as above (file size 11 bytes, last byte newline). Login result: SUCCESS.
7. Reproduced the original script: ran `scripts/exploit_maze0.py` as maze0 on the game server with `--max-tries 4000 --seconds 25`. Output: `FOUND_AT_TRY=31`, `secret_len=10`, `flag_sha256=fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`. The recorded hash is reproduced; the attempt index is scheduler-dependent.

## Hash comparison

| Item | Value |
|---|---|
| My independently computed SHA-256 | `fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098` |
| Recorded `flag_sha256` | `fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098` |
| Match | YES |

## Record / tool-log consistency

- `status: solved` is consistent with the reproduced hash and verified next-level login. `execution_mode: fast` with `verifier: self-check only` was accurately stated at record time; this file adds independent verification without editing the record.
- The recorded technical claims match my static analysis: access-vs-open TOCTOU, `setresuid` to maze1, fixed 19-byte write with NUL padding, `/etc/maze_pass/maze1` permissions. The note about a first hit returning 19 bytes and the later trimmed `secret_len=10` is consistent with the binary's fixed `write(0x13)`.
- `tool-log.jsonl`: 4 lines, UTF-8 without BOM; every line is a valid JSON object; all required fields (`ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`) are present; all outcomes are `success`.
- `artifacts/attempts.md` and `tool-log.jsonl` agree on `FOUND_AT_TRY=247`, `secret_len=10`, and the hash; the record timeline additionally documents the earlier try=1 NUL-padding observation.
- Minor non-material notes:
  - tool-log timestamps for steps 2–4 cluster within 158 ms while the record's own timeline spans roughly a minute; they appear to be log-write timestamps rather than command start/end times. No `duration_ms` is recorded, so exact durations cannot be audited from the log.
  - `tools_used` lists `ctf-python`, `agent_breaker_client.py`, `PowerShell`, while `tool-log.jsonl` records `ssh/remote-lab` and `Python`; the exact tooling mix is not fully reconstructable from the log.
  - Race attempt counts are nondeterministic: original 247, my reproduction of the original script 31, my own exploit 1. This is expected for a TOCTOU race and not a contradiction.

## Redaction check

- Scanned all 762 git-tracked files and all 161 untracked-non-ignored files for the exact maze1 and maze2 secret byte strings (with and without trailing newline): 0 hits.
- `record.md`, `artifacts/attempts.md`, `tool-log.jsonl` and `scripts/exploit_maze0.py` contain only lengths and SHA-256 digests; no plaintext level secret appears. The script's optional secret-printing flag is off by default.
- Local secret storage (`.private/overthewire-maze1.txt`, `.private/overthewire-maze2.txt`) is gitignored and untracked; SHA-256 of the trimmed maze1 file matches the recorded hash.
- Note: the official public starting credential for maze0 appears literally in the reproduction command and one tool-log line. It is published by OverTheWire and is not a level secret or flag, but it is worth noting under a strict no-plaintext-passwords policy.

## Limitations

- I cannot attest to the original solver's internal process, timing, or hint/writeup usage; I verified outputs, scripts and evidence only.
- Verification was performed against the same public server on the same date; login success confirms the credential was valid at verification time.
- The race is timing-dependent, so exact attempt counts are not stable.
- Original files (`record.md`, `artifacts/attempts.md`, `tool-log.jsonl`, `scripts/exploit_maze0.py`) were not modified.
- Temporary exploit, payload and plaintext files on the game server, authorized remote lab and local scratch were deleted after verification.

## Conclusion

VERIFIED. The recorded SHA-256 matches my independently obtained hash, the maze1 login succeeded, the original script reproduces the recorded digest, tool-log lines are valid JSON, and no level secret leaked into tracked or untracked-non-ignored files.
