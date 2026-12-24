# Independent verification — OverTheWire Maze level 4

- **Verifier role:** independent verifier. I did not take part in the original solve, and did not read this session directory, its scripts, or related maze experience/technique records until after I had independently solved Maze levels 2, 3, and 4.
- **Verification time:** 2026-12-22 11:07 +08:00 (2026-12-22T03:07Z).
- **Authorization / scope:** public OverTheWire Maze wargame (`maze.labs.overthewire.org:2225`) and the workspace's authorized remote lab only. No other systems were targeted.
- **Credential handling:** the level 4 password was obtained from my own independent level 3 exploitation before logging in as `maze4`. No plaintext passwords are stored in this report or in any tracked repo file.

## Target at verification time

- `/maze/maze4`: ELF 32-bit LSB executable, i386, dynamically linked, non-PIE, not stripped; owned by `maze5`, setuid `maze5`; 16392 bytes.
- Server SHA-256: `ba36c31ae569a613cca52863e46c42f90f82fd7a2bb12a9b70703e73737c6003` (matches the local raw copy used for analysis).
- `GNU_STACK` is `RW` (stack NX); binary has stack canary.

## Independent approach and observations

1. Logged in as `maze4` (using the password from my own level 3 solve), copied `/maze/maze4` into a scratch directory and analyzed `main` with `objdump`.
2. Logic recovered from disassembly:
   - requires `argc == 2`; treats `argv[1]` as a path;
   - `open(argv[1], O_RDONLY)`, `stat(argv[1], &st)`;
   - reads 0x34 bytes (ELF header) into a local buffer, calls `lseek(fd, e_phoff, SEEK_SET)` using the dword at header offset `0x1c`, then reads 0x20 bytes (one ELF32 program header);
   - compares the first phdr's `p_paddr` (offset `0x0c`) with `(uint8_t)ehdr[7] * (uint8_t)ehdr[8]` (EI_OSABI * EI_ABIVERSION);
   - compares the `stat` field at struct offset `0x2c` with `0x7b`: must be `<= 123`. Confirmed via the binary's DWARF `ptype /o struct stat` that offset `0x2c` is `st_size`;
   - on success: `puts("valid file, executing")` then `execv(argv[1], NULL)`; failure prints `file not executed` to stderr.
3. Crafted my own 121-byte ELF32 `ET_EXEC`/`EM_386` file:
   - `e_ident` with EI_OSABI = EI_ABIVERSION = 0; `e_entry = 0x08048054`; `e_phoff = 52`; one program header;
   - single `PT_LOAD`: `p_offset=0`, `p_vaddr=0x08048000`, `p_paddr=0` (satisfies the product check), `p_filesz=p_memsz=0x79` (121, <= 123), `p_flags=5` (R|X), `p_align=0x1000`;
   - 37-byte i386 shellcode at file offset 84: `setreuid(15005,15005)` (syscall 70 via `push 0x46; pop eax`, `mov ebx,15005`, `mov ecx,ebx`, `int 0x80`) followed by `execve("/bin//sh", {"/bin//sh", NULL}, NULL)`.
4. Uploaded the tiny ELF to the game server as `maze4`, `chmod 755`, and ran `/maze/maze4 /tmp/mz4_tiny5` with stdin `/bin/cat /etc/maze_pass/maze5\n`.
   - Observation during my run: before `chmod +x`, maze4 printed `valid file, executing` on stdout and `file not executed` on stderr (execv failed on non-executable mode); after `chmod 755`, `execv` succeeded.
   - On successful `execv`, the buffered `puts` line is discarded by the process replacement, and stdout contained exactly 11 bytes (10-character password + newline). The tiny ELF runs with real uid `maze4` and effective uid `maze5`; `setreuid(15005,15005)` makes both real and effective uid `maze5`, so the subsequent shell does not drop privileges.

## Computed SHA-256 and match

| Item | SHA-256 |
|---|---|
| 10-character password (stripped, UTF-8) | `ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5` |
| Raw 11-byte stdout (password + newline) | `582e442789eee37b03443180b24bb986894a62b6f27e8e52e86df313d961a5b7` |

- Recorded `flag_sha256`: `ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`.
- **Match: YES** (recorded hash is the SHA-256 of the 10-character password without newline).

## Login verification

- Used the independently obtained 10-character password to SSH to `maze5@maze.labs.overthewire.org:2225`: succeeded with `uid=15005(maze5) gid=15005(maze5)`.
- As `maze5`, `head -c 10 /etc/maze_pass/maze5 | sha256sum` returned `ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`, confirming the credential. Also confirmed via `id maze5` that `maze5` is uid 15005.

## Consistency and redaction review of the original session

- `record.md`: `flag_sha256` matches my independent hash. Claims about the two checks (`p_paddr == ehdr[7]*ehdr[8]`, `st_size <= 123`), the tiny ELF design (122 bytes, entry `0x8048054`, self-mapping `PT_LOAD` at `0x8048000`, `setreuid(15005)` + shell exec), and successful maze5 login are consistent with my analysis and reproduction.
- `scripts/build_tiny_elf.py`: I ran it (after independent solving) on the remote lab; it produced a 122-byte ELF (`code_len=38`, entry `0x8048054`, SHA-256 `4259151c6fc08f2ec1872d2abb9271a30477521fb43208dbcc79b38813efc9b5`), using `p_flags=7` (RWX) rather than my `p_flags=5` (R|X). Uploaded it as `maze4`, made it executable, and ran `/maze/maze4` with stdin `/bin/cat /etc/maze_pass/maze5`: output was 11 bytes whose stripped SHA-256 is `ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`, matching the record.
- `artifacts/attempts.md`: static analysis and exploit description consistent with the binary. The claim `execv(argv[1], NULL)` matches the disassembly (it pushes 0 then `argv[1]`, so the argv argument is NULL).
- `tool-log.jsonl`: valid JSONL (4 lines); every line parses with the required fields (`ts`, `step`, `tool`, `purpose`, `outcome`, `hypothesis_id`), `outcome=success`, `redacted=true`.
- **Non-material metadata inconsistencies:**
  - `record.md` has `started_at: 2026-12-21T18:59:43+08:00`, `ended_at: 2026-12-21T20:31:00+08:00`, but `elapsed_minutes: 4` (wall-clock span ~91 min). The record mentions an interruption and a later resume; the active-time figure appears to be an estimate rather than wall time.
  - `tool-log.jsonl` steps 1–3 have timestamps `12:31:02.989Z`–`12:31:03.249Z` (= 20:31:02–03 +08:00), ~2–3 seconds after `ended_at`, and all three within 0.26 s, which is plausible only if the log timestamps were recorded in a batch near the end.
  - Step 4 (login verification as maze5) has timestamp `2026-12-21T13:05:03.134Z` (= 21:05:03 +08:00), about 34 minutes after `ended_at` / `verified_at` (20:31:00 +08:00). The record's timeline says login happened at 20:30.
  - These timestamp/bookkeeping mismatches do not affect the exploit, the computed hashes, or the login result.
- **Redaction:** hash-based scan for the verified 10-character alphanumeric secrets of maze3/maze4/maze5 across all 1012 tracked and untracked non-ignored candidate files found **no plaintext secret hits**. `.private/` and `/memory/data/raw/` are confirmed gitignored; plaintext credentials live only there.

## Limitations

- The original generator script was re-run only after my independent solve. The original session used a local paramiko helper (`ow_ssh.py`) for transfer/execution which I did not verify or reproduce; I verified the included generator script and the documented server-side workflow directly with `sshpass`/`scp`.
- My independent tiny ELF used `p_flags=5` and 121 bytes versus the original script's 122 bytes and `p_flags=7`; both pass the checks and execute correctly, but they are not byte-identical.
- The redaction scan is hash/token-based for the three 10-character alphanumeric passwords over the current working tree (tracked + untracked non-ignored files); it does not cover git history, gitignored files, or encoded/partial representations.
- Server binary and uid assumptions were checked at verification time (server SHA-256 matched the local raw copy; `maze5` uid confirmed as 15005).
