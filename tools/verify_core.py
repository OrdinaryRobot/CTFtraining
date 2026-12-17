#!/usr/bin/env python3
"""CTF 工作区 Python 工具链自检（只做无害的本地/内存计算，不访问网络）。

用法:
    .venv\\Scripts\\python.exe tools\\verify_core.py
退出码 0 = 全部通过；非 0 = 有失败项（会打印 FAIL）。
"""
from __future__ import annotations

import importlib.metadata as md
import os
import sys
import tempfile
import traceback

results: list[tuple[str, bool, str]] = []


def check(name: str):
    def deco(fn):
        try:
            detail = fn()
            results.append((name, True, str(detail)))
        except Exception as exc:  # noqa: BLE001 - report every failure
            results.append((name, False, f"{type(exc).__name__}: {exc}"))
        return fn

    return deco


@check("python")
def _python():
    return sys.version.split()[0]


@check("pwntools")
def _pwntools():
    from pwn import cyclic

    c = cyclic(20)
    assert isinstance(c, bytes) and len(c) == 20
    return f"{md.version('pwntools')} cyclic(20) OK"


@check("pycryptodome")
def _pycryptodome():
    from Crypto.Cipher import PKCS1_OAEP
    from Crypto.PublicKey import RSA

    key = RSA.generate(1024)
    cipher = PKCS1_OAEP.new(key.publickey())
    msg = b"ctf-roundtrip"
    assert PKCS1_OAEP.new(key).decrypt(cipher.encrypt(msg)) == msg
    return f"{md.version('pycryptodome')} RSA-OAEP roundtrip OK"


@check("z3-solver")
def _z3():
    from z3 import Int, Solver, sat

    x = Int("x")
    s = Solver()
    s.add(x * x == 49, x > 0)
    assert s.check() == sat and s.model()[x].as_long() == 7
    return f"{md.version('z3-solver')} solve x*x=49 -> 7 OK"


@check("sympy")
def _sympy():
    from sympy import factorint

    assert factorint(360) == {2: 3, 3: 2, 5: 1}
    return f"{md.version('sympy')} factorint(360) OK"


@check("capstone")
def _capstone():
    from capstone import CS_ARCH_X86, CS_MODE_64, Cs

    ins = list(Cs(CS_ARCH_X86, CS_MODE_64).disasm(bytes.fromhex("554889e5c3"), 0x1000))
    mn = [i.mnemonic for i in ins]
    assert mn[:3] == ["push", "mov", "ret"], mn
    return f"{md.version('capstone')} disasm {mn} OK"


@check("keystone-engine")
def _keystone():
    from keystone import KS_ARCH_X86, KS_MODE_64, Ks

    enc, cnt = Ks(KS_ARCH_X86, KS_MODE_64).asm("nop; ret")
    assert bytes(enc) == b"\x90\xc3" and cnt == 2
    return f"{md.version('keystone-engine')} assemble nop;ret OK"


@check("unicorn")
def _unicorn():
    from unicorn import UC_ARCH_X86, UC_MODE_64, Uc
    from unicorn.x86_const import UC_X86_REG_RAX

    uc = Uc(UC_ARCH_X86, UC_MODE_64)
    uc.mem_map(0x1000, 0x1000)
    # mov rax, 0x42 ; nop  (no `ret`: no stack needs to be mapped)
    code = bytes.fromhex("48c7c04200000090")
    uc.mem_write(0x1000, code)
    uc.emu_start(0x1000, 0x1000 + len(code))
    assert uc.reg_read(UC_X86_REG_RAX) == 0x42
    return f"{md.version('unicorn')} emu mov rax,0x42 -> 0x42 OK"


@check("scapy")
def _scapy():
    from scapy.all import ICMP, IP, rdpcap, wrpcap

    p = os.path.join(tempfile.gettempdir(), f"ctf_smoke_{os.getpid()}.pcap")
    try:
        wrpcap(p, [IP(dst="127.0.0.1") / ICMP()])
        assert len(rdpcap(p)) == 1
    finally:
        if os.path.exists(p):
            os.remove(p)
    return f"{md.version('scapy')} pcap write/read OK"


@check("Pillow")
def _pillow():
    from PIL import Image

    im = Image.new("RGB", (8, 8), (1, 2, 3))
    assert im.getpixel((0, 0)) == (1, 2, 3)
    return f"{md.version('pillow')} image create/read OK"


@check("numpy+opencv")
def _opencv():
    import cv2
    import numpy as np

    arr = np.zeros((8, 8, 3), dtype=np.uint8)
    assert cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY).shape == (8, 8)
    return f"cv2 {cv2.__version__} / numpy {np.__version__} OK"


@check("pyelftools+pefile")
def _binary_parsers():
    import pefile
    from elftools.elf.elffile import ELFFile  # noqa: F401

    return f"pefile {pefile.__version__} / pyelftools {md.version('pyelftools')} import OK"


@check("cryptography")
def _cryptography():
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    key = b"\x00" * 32
    ct = AESGCM(key).encrypt(b"\x01" * 12, b"hello", None)
    assert AESGCM(key).decrypt(b"\x01" * 12, ct, None) == b"hello"
    return f"{md.version('cryptography')} AES-GCM roundtrip OK"


@check("gmpy2")
def _gmpy2():
    import gmpy2

    assert int(gmpy2.invert(3, 11)) == 4
    return f"{gmpy2.version()} modular inverse OK"


@check("androguard")
def _androguard():
    import androguard  # noqa: F401

    return f"{md.version('androguard')} import OK"


@check("frida")
def _frida():
    import frida

    return f"frida {md.version('frida')} import OK"


@check("requests+httpx+bs4+flask+pyjwt")
def _web_py():
    import bs4  # noqa: F401
    import flask  # noqa: F401
    import httpx  # noqa: F401
    import jwt  # noqa: F401
    import requests  # noqa: F401

    return " / ".join(
        f"{m} {md.version(m)}"
        for m in ("requests", "httpx", "beautifulsoup4", "flask", "pyjwt")
    )


def main() -> int:
    failed = 0
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        failed += 0 if ok else 1
    print(f"\nSUMMARY: {len(results) - failed}/{len(results)} passed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
