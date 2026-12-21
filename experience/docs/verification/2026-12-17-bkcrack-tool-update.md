# 2026-12-17 工具更新：bkcrack 1.8.1 加入 bootstrap / 自检

> 目录迁移说明（2026-12-20 补注）：本报告写于工作区目录重构之前，变更列表与原始输出保留原样；文中 `tools/`、`scripts/`、`data/`、`training/` 对应当前的 `tooling/tools/`、`tooling/scripts/`、`memory/data/`、`memory/training/`，下方命令与复现已按当前布局更新。

## 变更

- `tools/manifest.json`：新增 `bkcrack 1.8.1`（win64）下载项与 `external_cli_checks.bkcrack`。
- `tools/bootstrap.ps1`：新增下载、SHA-256 校验、解压 `bkcrack-1.8.1-win64.zip` 到 `tools/local/bkcrack/`。
  - URL: https://github.com/kimci86/bkcrack/releases/download/v1.8.1/bkcrack-1.8.1-win64.zip
  - archive sha256: `B35BA316170486E827DD41BE2A771DB06C75A309E660EFC87217418149CA498A`（162,738 bytes）
  - entry: `tools/local/bkcrack/bkcrack-1.8.1-win64/bkcrack.exe`（gitignored）
- `scripts/verify-tools.ps1`：新增 `[PASS] misc/forensics bkcrack: 1.8.1 ...` 检查。
- `tools/env.ps1`：将 `tools\local\bkcrack\bkcrack-1.8.1-win64` 加入 dot-source 后的 PATH。
- `tools/README.md`、`docs/TOOLS.md`、`README.md`：补充 bkcrack 的工具清单和用法。

## 验证

命令：`powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\verify-tools.ps1`

```text
== CTF training workspace tool verification ==
root: D:\Github\CTFtraining
[PASS] venv python: Python 3.12.14
[PASS] python CTF libraries: SUMMARY: 17/17 passed
[PASS] sqlmap (web): 1.10.12#pip (version string matched; exit=0)
[PASS] dirsearch (web): v0.4.3
[PASS] tshark (forensics/misc): 4.4.8
[PASS] java: 17.0.12
[PASS] jadx (mobile): 1.5.7
[PASS] apktool (mobile): 3.0.3
[PASS] frida CLI (mobile): 17.32.1 (client only; device/server not tested)
[PASS] misc/forensics bkcrack: 1.8.1 (ZipCrypto known-plaintext helper)
[INFO] exists (not launched/verified): tools\local\legacy\web\BurpSuite_Pro_V2026.2
[INFO] exists (not launched/verified): tools\local\legacy\逆向\IDA_Pro_v7.0_Portable\ida64.exe
[INFO] exists (not launched/verified): tools\local\legacy\逆向\ExeinfoPe\exeinfope.exe
[INFO] exists (not launched/verified): tools\local\legacy\杂项\010 Editor
[INFO] exists (not launched/verified): tools\local\legacy\杂项\CyberChef_v9.46.0
[INFO] exists (not launched/verified): tools\local\legacy\杂项\Stegsolve.jar
SUMMARY: passed=10 failed=0
```

- `bkcrack --version` → `bkcrack 1.8.1 - 2025-10-25`，退出码 0。
- 干净的首次 `bootstrap.ps1` 下载路径已用缓存 zip 重新验证（见 session Addendum / 命令记录）；若缓存不存在则从 manifest URL 下载并校验 SHA-256。
- 首轮 pass=9 的历史基线保留在 [2026-12-17-tool-verification.md](2026-12-17-tool-verification.md)，未覆盖。

## 干净环境复现（本题）

1. `git clone` 仓库；`powershell -NoProfile -ExecutionPolicy Bypass -File tooling\tools\bootstrap.ps1`（安装 `tooling\.venv`、下载校验 jadx/apktool/bkcrack）。
2. 从官方仓库下载附件 `The-truth-of-Plain_7b3fc647885f3723efd0a67418548f05.tar.gz`（see session record for URL），校验 SHA-256 `b618242d351e90d6c9cdd5ef4de22af0117753c1a699f9bfaec42c988e8ea2ae`，解压到 `memory/data/raw/train/misc/rwctf6-2024-misc-truth-of-plain/extracted/`（`packet.pcap`、`Secret.zip`）。
3. `. .\tooling\tools\env.ps1`；运行 `ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`。
4. 预期退出码 0，输出复现的 flag；`flag_sha256=6e2d3649562e4d64c7488c91875e3dd8f0749af61acf970afa7fcb8d6e143a9a`。

> `solve.py` 是**回放脚本**：替换表 M 与 zip 内部 keys 已硬编码；它不重做替换表恢复或 bkcrack 攻击搜索本身。详见脚本 docstring 与 session Addendum。
