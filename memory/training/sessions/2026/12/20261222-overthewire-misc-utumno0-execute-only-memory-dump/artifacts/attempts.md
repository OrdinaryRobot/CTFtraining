# OverTheWire Utumno level 0 — execute-only memory dump evidence

- Target: `utumno.labs.overthewire.org:2227`, user `utumno0` (official public starting credentials).
- Binary `/utumno/utumno0`: 32-bit ELF, mode `0110` (`---x--x---`), owned `utumno1:utumno0`, execute-only; `cat`/`cp` fail with Permission denied. `/utumno/utumno0_hard` is the setuid-utumno1 variant; both print `Read me! :P` and do not read argv/stdin.
- `strings`/`objdump`/`ltrace`/`gdb` cannot read the file directly.

## Approach (H1)

- Compiled a 32-bit `LD_PRELOAD` shared library (`scripts/dump_utumno0.c`) whose constructor runs inside the non-setuid `/utumno/utumno0` process and writes its own mapped image `0x08048000..0x0804c000` (0x4000 bytes) to `/tmp/ut0_dump.bin` via raw `write(2)`.
- Run: `gcc -m32 -shared -fPIC dump_utumno0.c -o /tmp/dump0pre.so; LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null`
- Dumped file size 16384 bytes; `strings` revealed `password: <redacted>` in `.rodata` while program only prints `Read me! :P`.
- Extracted password locally to gitignored `.private/overthewire-utumno1.txt`; computed SHA-256; verified login as `utumno1`.

## Result & verification

- `secret_len=10`; `flag_sha256=264d2d71df66ac361df74f21819aaa7f4bea340ccd83d582684e61a89bcf53c4`.
- Login as `utumno1@utumno.labs.overthewire.org:2227` succeeded (`uid=16001(utumno1)`, `LOGIN_OK`).
- Plaintext password only in local gitignored `.private/`; not stored in repo. Self-check only; no independent verifier.
