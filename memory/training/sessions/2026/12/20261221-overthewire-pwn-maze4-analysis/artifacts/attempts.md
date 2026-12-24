# OverTheWire Maze level 4 — tiny ELF file-check bypass evidence

- Target: OverTheWire Maze `maze4` (`maze.labs.overthewire.org:2225`, user `maze4`; setuid `maze5`, i386 ELF, non-PIE, Canary, NX).
- Raw binary copy (gitignored): `memory/data/raw/train/pwn/overthewire-maze-4/maze4`.

## Static analysis (main)

- `argc` must be 2; `argv[1]` is a file path.
- `open(argv[1], O_RDONLY)` → `stat(argv[1], &st)`.
- `read(fd, elf_hdr, 0x34)` (52 bytes); `lseek(fd, *(uint32_t*)(elf_hdr+0x1c) /* e_phoff */, SEEK_SET)`; `read(fd, phdr, 0x20)` (first program header).
- Checks:
  - `*(uint32_t*)(phdr+0x0c) /* p_paddr */ == (uint8_t)elf_hdr[7] * (uint8_t)elf_hdr[8]` (EI_OSABI * EI_ABIVERSION);
  - `st_size <= 0x7b` (123 bytes).
- If both pass: `puts("valid file, executing"); execv(argv[1], NULL);` — `maze4` is setuid `maze5`, so executed file runs with euid=maze5 (then our payload calls setreuid(15005,15005) to keep privileges before execve shell).

## Exploit (H1)

- `scripts/build_tiny_elf.py` builds a 122-byte ELF32 ET_EXEC (`EM_386`):
  - `e_ident[7]=e_ident[8]=0` and `p_paddr=0` → product check passes;
  - one `PT_LOAD` at `0x08048000` (offset 0, RWX, filesz=memsz=122); `e_entry=0x08048054`;
  - 38-byte i386 shellcode at offset 84: `setreuid(15005,15005)` (syscall 70 / 0x46) then `execve("//bin//sh", ["//bin//sh", NULL], NULL)`.
- Uploaded to `/tmp/maze4work/tiny` (chmod 755) on the game server.
- Ran `/maze/maze4 /tmp/maze4work/tiny` with stdin:
  `cat /etc/maze_pass/maze5\nexit\n`
  The spawned shell (uid/euid 15005 after setreuid) printed the maze5 password.

## Result & verification

- `raw_len=11`, `secret_len=10`.
- `flag_sha256=ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`.
- Login verification as `maze5@maze.labs.overthewire.org:2225` succeeded (`uid=15005(maze5)`, `LOGIN_OK`).
- Plaintext password only in local gitignored `.private/overthewire-maze5.txt`; no plaintext in repo. Self-check only; no independent verifier.
- Note: exploit execution was interrupted once before output was recorded; re-ran from saved `/tmp/maze4work/tiny` after checking helper files, same result.
