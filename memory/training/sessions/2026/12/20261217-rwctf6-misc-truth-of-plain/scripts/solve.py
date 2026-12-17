#!/usr/bin/env python3
r"""REPLAY script for RWCTF 6th "The truth of Plain" (not a general solver).

What is replayed: the Lightsocks decode S-box in M and the ZipCrypto internal
keys in ZIP_KEYS were recovered once during analysis and are embedded here.
This script re-reads the official packet.pcap, derives the ZIP password from
the decoded /key HTTP response, uses bkcrack with the embedded keys to decrypt
Secret.zip, and extracts Document/flag. It does NOT redo the substitution
recovery or the known-plaintext attack from scratch.

Clean-environment reproduction (Windows PowerShell):
  1. powershell -NoProfile -ExecutionPolicy Bypass -File tooling\tools\bootstrap.ps1
     (installs the pinned .venv packages and downloads/verifies bkcrack 1.8.1)
  2. Download the official attachment (URL + SHA-256 are in the session record
     and challenge metadata) to:
       memory/data/raw/train/misc/rwctf6-2024-misc-truth-of-plain/truth-of-plain.tar.gz
     then extract it into .../extracted/ so packet.pcap and Secret.zip exist.
  3. . .\tooling\tools\env.ps1
  4. ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py

Prereqs: scapy in .venv, bkcrack 1.8.1 at
tooling/tools/local/bkcrack/bkcrack-1.8.1-win64/bkcrack.exe (gitignored; bootstrap).
The official attachments under memory/data/raw/ are local-only and gitignored.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

REPLAY_SCRIPT = True  # hard-codes recovered S-box and ZipCrypto keys
ROOT = Path(__file__).resolve().parents[7]
WORK = "memory/data/raw/train/misc/rwctf6-2024-misc-truth-of-plain/extracted"
BKCK = "tooling/tools/local/bkcrack/bkcrack-1.8.1-win64/bkcrack.exe"
ZIP_KEYS = ["368b7c25", "d8b6163f", "d5c85e0b"]

# Lightsocks decode S-box (cipher byte -> plaintext byte), recovered from known HTTP plaintext.
M = {0x89:"G",0x62:"E",0x6e:"T",0x30:" ",0xc1:"/",0x2f:"H",0x92:"P",0xb0:"1",0x14:".",0x56:"\r",0xca:"\n",0x0a:"o",0x45:"s",0x02:"t",0xcb:":",0x00:"U",0x1c:"e",0xc7:"r",0x35:"-",0xbf:"A",0xab:"g",0xee:"n",0x88:"W",0xdc:"2",0xfb:"c",0x01:"p",0xc4:"*",0xf4:"d",0xeb:"i",0x85:"y",0x2e:"C",0x9d:"K",0x5c:"l",0x0e:"v",0x2d:"S",0x3f:"z",0xa5:"9",0x12:"6",0x49:"8",0x23:"5",0x3e:"7",0x61:"0",0x8d:"k",0x54:"O",0xf1:"m",0x27:"h",0x1a:"3",0x40:"4",0xf5:"D",0xc9:"a",0x4b:"M",0x13:",",0x58:"J",0x48:"f",0x53:"u",0xcf:"q",0xdb:"w",0xd5:"F",0x65:"x",0x1d:"'",0xb2:"b",0x86:"j",0x5a:"I",0x67:'"',0xce:"R",0xe0:"l",0x99:"\x01",0x78:"\x00",0xf3:"\x05"}

def reassemble(pcap: Path):
    from scapy.all import IP, TCP, Raw, rdpcap
    dirs = defaultdict(list)
    for pkt in rdpcap(str(pcap)):
        if IP in pkt and TCP in pkt:
            t = pkt[TCP]; ip = pkt[IP]
            n = int(ip.len) - int(ip.ihl) * 4 - int(t.dataofs) * 4
            payload = bytes(t.payload)[:n] if Raw in pkt else b""
            if payload:
                dirs[(ip.src, t.sport, ip.dst, t.dport)].append((int(t.seq), payload))
    out = {}
    for key, segs in dirs.items():
        segs.sort(); pos = segs[0][0]; buf = bytearray()
        for seq, data in segs:
            if seq > pos: buf.extend(b"\0" * (seq - pos)); pos = seq
            if seq < pos: data = data[pos - seq:]
            buf.extend(data); pos += len(data)
        out[key] = bytes(buf)
    return out

def decode(b: bytes) -> str:
    return "".join(M.get(x, chr(x) if 32 <= x < 127 else "?") for x in b)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=str(ROOT / WORK))
    ap.add_argument("--bkcrack", default=str(ROOT / BKCK))
    args = ap.parse_args()
    raw = Path(args.raw_dir)
    streams = reassemble(raw / "packet.pcap")
    key_text = None
    for (src, sp, dst, dp), data in streams.items():
        if src == "192.168.5.74" and sp == 7009:
            text = decode(data)
            if "password is " in text:
                key_text = text
                break
    if key_text is None:
        raise SystemExit("could not locate decoded /key response")
    m = re.search(r"password is ([0-9a-f]{32})", key_text)
    if not m:
        raise SystemExit("could not extract ZIP password")
    password = m.group(1)
    print(f"[+] recovered zip password ({len(password)} hex chars)", file=sys.stderr)
    bc = Path(args.bkcrack)
    if not bc.is_file():
        raise SystemExit(f"bkcrack not found: {bc}")
    with tempfile.TemporaryDirectory() as td:
        dec = Path(td) / "Secret_decrypted.zip"
        subprocess.run([str(bc), "-C", str(raw / "Secret.zip"), "-k", *ZIP_KEYS, "-D", str(dec)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with zipfile.ZipFile(dec) as outer:
            doc = outer.read("Document.zip")
            key_plain = outer.read("key")
            assert len(key_plain) == 2008
            assert b"password is " + password.encode() in key_plain
            with zipfile.ZipFile(io.BytesIO(doc)) as inner:
                flag = inner.read("Document/flag", pwd=password.encode()).decode().strip()
    assert re.fullmatch(r"rwctf\{[0-9a-f]{64}\}", flag), "unexpected flag format"
    print(flag)
    print("flag_sha256=" + hashlib.sha256(flag.encode()).hexdigest(), file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
