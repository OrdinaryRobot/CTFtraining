# Independent verification — OverTheWire Maze level 1 (`maze1`)

- Verifier role: independent verifier (did not take part in the original solve).
- Verification window (UTC): 2026-12-21T10:20Z – 2026-12-21T10:35Z.
- Verified record: `record.md` (sha256 `82f8fb107b6494c0bdb8a9d5e92aafdb25abfbd2e8f039487f0632e7f9517350`), untouched by this verification.
- Target: public OverTheWire Maze wargame, `maze.labs.overthewire.org` port 2225. Level 1 was reached only after independently solving level 0 and verifying login as maze1.

## Independence

- I solved level 1 before reading any session record, attempt log, or script. The maze1 login credential used to fetch the target binary was the one I obtained myself at level 0.
- My payload was written from scratch and differs from the recorded script: I used a minimal 32-bit shared object compiled with `-nostdlib`, raw i386 `int 0x80` syscalls, and a `.init_array` constructor. The recorded script uses libc `open`/`read`/`write` symbols with `-Wl,-init,myinit` (DT_INIT).
- Transparency note: while preparing to solve level 1, I briefly inspected only the ELF header and dynamic symbol table of the local raw file `memory/data/raw/train/pwn/overthewire-maze-1/libc.so.4` and saw symbols `myinit`, `open`, `read`, `write`. I did not disassemble or reuse it; my approach was already determined from the target binary's `DT_NEEDED ./libc.so.4`, and I built my own payload independently. Later inspection established that this raw file is the compiled output of the recorded script (identical BuildID), not a game-provided artifact.

## What I independently observed and did

1. Binary identity: fetched `/maze/maze1` from the game server as maze1; SHA-256 `2b26fe0399873575fec89c8900503f490ef075daf5c22d06acdbfb35fe1fc7cd`, identical to the local raw copy at `memory/data/raw/train/pwn/overthewire-maze-1/maze1`. It is a setuid-maze2 i386 ELF, non-PIE, with debug info and symbols.
2. Static analysis: `readelf -d` shows `NEEDED [./libc.so.4]` followed by `NEEDED [libc.so.6]`; there is no RUNPATH. `main` only calls `puts` on a `.rodata` string `"Hello World!\n"` (the literal already ends in a newline, and `puts` appends another). Running `/maze/maze1` as maze1 without a `./libc.so.4` in the current directory fails in the dynamic loader (`cannot open shared object file`).
3. Independent exploit: compiled my own 32-bit shared object on the authorized remote lab with `gcc -m32 -shared -fPIC -nostdlib -fno-stack-protector -fno-builtin`. Its constructor uses raw i386 syscalls to open `/etc/maze_pass/maze2` (mode 0400, owned by maze2), read up to 63 bytes and write them to stdout. I uploaded it to a writable directory under `/tmp` on the game server as maze1 and ran `/maze/maze1` with that directory as CWD. The loader loaded my library as `./libc.so.4`; the constructor executed with euid maze2 and emitted 11 bytes (10-byte secret plus newline).
4. Independent SHA-256 (UTF-8, trimmed 10 bytes):
   `04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b`
   (SHA-256 of the untrimmed 11-byte raw output was `7121a5328322641c566b255c0a4a7a6edd05b688b35ff4b4a5a12f3332a63b58`.)
5. Login verification: logged in to `maze2@maze.labs.overthewire.org:2225` with the candidate; `id` returned `uid=15002(maze2) gid=15002(maze2)`. As maze2, read `/etc/maze_pass/maze2` and hashed its first 10 bytes: same SHA-256 as above (file size 11 bytes, last byte newline). Login result: SUCCESS.
6. Reproduced the original payload: compiled `scripts/libc_so4.c` with the recorded command `gcc -m32 -shared -nostdlib -fPIC -Wl,-init,myinit scripts/libc_so4.c -o libc.so.4`. The result is a 32-bit shared object with `DT_INIT=0x1040`, `myinit` at 0x1040, and BuildID `fbdcf7b6d49f6ebb7cdcb6042058e38ab4611203` (identical to the local raw `libc.so.4`). Ran it on the game server as maze1: raw output length 25 bytes; splitting at `Hello World!` and stripping whitespace gave `secret_len=10` and SHA-256 `04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b`.
7. Raw-length check: the 25-byte raw claim is correct — the 11-byte secret file plus the binary's own output (`puts` on `"Hello World!\n"` = `Hello World!\n\n`, 14 bytes) totals 25 bytes. Confirmed `.rodata` bytes end with `0a 00` and observed 14 bytes from a run where the payload's open failed under maze0.

## Hash comparison

| Item | Value |
|---|---|
| My independently computed SHA-256 | `04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b` |
| Recorded `flag_sha256` | `04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b` |
| Match | YES |

## Record / tool-log consistency

- `status: solved` is consistent with the reproduced hash and verified next-level login. `execution_mode: fast` with `verifier: self-check only` was accurately stated at record time; this file adds independent verification without editing the record.
- The recorded technical claims match my analysis: `./libc.so.4` relative DT_NEEDED loaded from CWD, constructor running with euid maze2, secret read from `/etc/maze_pass/maze2`, and raw 25-byte output consisting of secret plus `Hello World!` output. The record's parsing discussion (initially including main's output, then splitting before `Hello World!`) is coherent.
- `tool-log.jsonl`: 4 lines, UTF-8 without BOM; every line is a valid JSON object; all required fields (`ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`) are present; all outcomes are `success`.
- `artifacts/attempts.md`, `tool-log.jsonl` and the record agree on `secret_len=10` and the hash. The reproduction command works as written.
- Minor non-material notes:
  - tool-log timestamps for steps 3–4 are 119 ms apart while the record timeline spans about two minutes; they appear to be log-write timestamps rather than command start/end times, and no `duration_ms` is recorded.
  - `tools_used` lists `ctf-python`, `agent_breaker_client.py`, `PowerShell`, while `tool-log.jsonl` records `ssh/remote-lab` and `gcc`; the exact tooling mix is not fully reconstructable from the log.
  - `artifacts/attempts.md` refers to the local raw `libc.so.4` as a "local raw copy"; it is actually the compiled exploit payload derived from `scripts/libc_so4.c` (confirmed by matching BuildID). The record's section 8 describes it as a payload, which is accurate.

## Redaction check

- Scanned all 762 git-tracked files and all 161 untracked-non-ignored files for the exact maze1 and maze2 secret byte strings (with and without trailing newline): 0 hits.
- `record.md`, `artifacts/attempts.md`, `tool-log.jsonl` and `scripts/libc_so4.c` contain no plaintext level secret; only lengths and SHA-256 digests. The tool-log verification step uses a placeholder for the gitignored secret file.
- Local secret storage (`.private/overthewire-maze1.txt`, `.private/overthewire-maze2.txt`) is gitignored and untracked; the trimmed contents' SHA-256 values match both recorded hashes.
- The maze1 record/tool-log does not embed even the public maze0 starting credential; the payload source contains only the path `/etc/maze_pass/maze2`.

## Limitations

- I cannot attest to the original solver's internal process, timing, or hint/writeup usage; I verified outputs, scripts and evidence only.
- Verification was performed against the same public server on the same date; login success confirms the credential was valid at verification time.
- Original files (`record.md`, `artifacts/attempts.md`, `tool-log.jsonl`, `scripts/libc_so4.c`) were not modified.
- Temporary exploit, payload and plaintext files on the game server, authorized remote lab and local scratch were deleted after verification.

## Conclusion

VERIFIED. The recorded SHA-256 matches my independently obtained hash, the maze2 login succeeded, the original payload reproduces the recorded digest and raw output length, tool-log lines are valid JSON, and no level secret leaked into tracked or untracked-non-ignored files.
