# 工具环境（tools/）

> 路径说明：本文位于 `tooling/tools/`，下文命令与路径以 `tooling/` 为当前目录书写（例如 `tools\env.ps1` 即 `tooling\tools\env.ps1`，`.venv` 实际位于 `tooling\.venv`；根目录 `.venv` 只是本机的兼容 junction）。从仓库根目录执行时请加 `tooling\` 前缀，如 `. .\tooling\tools\env.ps1`。

完整盘点、验证输出与手动安装步骤见 [docs/TOOLS.md](../../experience/docs/TOOLS.md)；机器可读清单见 [tools/manifest.json](manifest.json)。

## 1. 启用环境（当前 PowerShell 会话）

```powershell
cd D:\Github\CTFtraining
. .\tools\env.ps1        # 注意开头的点（dot-source）
ctf-python tools\verify_core.py
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\verify-tools.ps1
```

`env.ps1` 只修改当前进程的环境变量：设置 `CTF_ROOT`、`PYTHONUTF8`、`PYTHONIOENCODING`，把 `.venv\Scripts`、`tools\bin`、`tools\local\jadx\bin`、`tools\local\wireshark` 加入当前会话 PATH。它不安装任何东西。若 PowerShell 禁止运行脚本，使用 `powershell -ExecutionPolicy Bypass -File <脚本>`，或直接用 `.venv\Scripts\python.exe` 调用 Python 脚本。

可用入口（dot-source 后或通过 `tools\bin\*.cmd`）：

| 命令 | 说明 | 示例 |
|---|---|---|
| `ctf-python <args>` | 仓库 `.venv` 的 Python 3.12 | `ctf-python tools\verify_core.py` |
| `sqlmap <args>` | SQLMap 1.10.12（PyPI 官方包） | `sqlmap --version --non-interactive` |
| `dirsearch <args>` | dirsearch 0.4.3（旧工具箱副本） | `dirsearch --version` |
| `jadx <args>` | jadx 1.5.7 | `jadx --version` |
| `apktool <args>` | apktool 3.0.3（Java 17） | `apktool --version` |
| `tshark <args>` | tshark 4.4.8（离线 pcap） | `tshark -r capture.pcap` |
| `frida <args>` | frida CLI 17.32.1（客户端） | `frida --version` |
| `bkcrack <args>` | bkcrack 1.8.1（ZipCrypto 已知明文助手；env.ps1 将其目录加入 PATH） | `bkcrack --version` |
| `tools\bin\ctf-check.cmd [--strict]` | 仓库检查（追加的便利包装） | `tools\bin\ctf-check.cmd --strict` |
| `tools\bin\ctf-verify.cmd` | 工具验证（追加的便利包装） | `tools\bin\ctf-verify.cmd` |

## 2. 重建环境（幂等）

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\bootstrap.ps1
```

`bootstrap.ps1`（可用 `-PythonExe <path>` 指定 Python、`-SkipPip` 跳过装包）会：
1. 若 `.venv` 不存在，寻找 Python ≥3.11 的 64 位解释器并 `python -m venv .venv`；
2. 安装 `tools\requirements-lock.txt` 中锁定的 Python 包；
3. 下载固定版本的 jadx、apktool 与 bkcrack，并按 SHA-256 校验（已缓存且哈希正确时复用）；
4. 为旧工具箱创建 `tools\local\legacy` 和 `tools\local\wireshark` 的本地 junction；
5. 运行 `tools\verify_core.py`。

> 新机器首次运行需要网络（PyPI/GitHub）。本机已下载并校验（详见 `docs/verification/` 与 `tools/manifest.json`）。`bootstrap.ps1` 不会自动运行 `scripts\verify-tools.ps1`，请按第 1 节手动执行。
> 旧工具箱不存在时：仅影响 dirsearch/tshark 与 GUI 工具；Python 工具仍可安装使用，脚本会给出 warning。

## 3. 目录与提交边界

| 路径 | 是否提交 | 内容 |
|---|---|---|
| `tools/requirements.txt` | ✅ | 直接/重要依赖（版本固定） |
| `tools/requirements-lock.txt` | ✅ | 全量 `pip freeze` 锁定版本（已安装验证） |
| `tools/manifest.json` | ✅ | 工具版本、来源 URL、SHA-256、验证结论、已知缺口；修改依赖/下载版本后必须同步更新 |
| `tools/verify_core.py` | ✅ | 17 项 Python 工具本地/内存功能测试（无网络目标） |
| `tools/bootstrap.ps1`、`tools/env.ps1` | ✅ | 环境重建与当前会话启用 |
| `tools/bin/*.cmd` | ✅ | ASCII 命令包装器（ctf-python/sqlmap/dirsearch/jadx/apktool/tshark + 便利的 ctf-check/ctf-verify） |
| `tools/local/` | ❌（gitignore） | 下载的 jadx/apktool/bkcrack、legacy/wireshark junction、旧工具箱实际内容 |
| `tools/downloads/` | ❌（gitignore） | jadx zip 等下载缓存 |
| `.venv/`（`tooling/.venv`；根目录 `.venv` 为本地 junction） | ❌（gitignore） | Python 虚拟环境 |

## 4. 当前验证结果与限制

- 2026-12-17 基线（`scripts\verify-tools.ps1`）：**passed=10, failed=0**（加入 bkcrack 后复测）；`tools/verify_core.py` **17/17 passed**；另有 6 个仅存在性检查的 GUI `[INFO]`。原始首轮输出见 [docs/verification/2026-12-17-tool-verification.md](../../experience/docs/verification/2026-12-17-tool-verification.md)，升级复测见 [docs/verification/2026-12-17-bkcrack-tool-update.md](../../experience/docs/verification/2026-12-17-bkcrack-tool-update.md)。
- 每个方向已验证的核心工具：Web=sqlmap/dirsearch；逆向=capstone/keystone/unicorn；Pwn=pwntools（导入/cyclic/ROP 导入）；Crypto=pycryptodome/z3/sympy/gmpy2；杂项/取证=tshark/scapy/Pillow/**bkcrack**；移动=jadx/apktool/frida 客户端/androguard。
- **未验证/本机不可用（原因与手动步骤见 docs/TOOLS.md 第 4 节）**：WSL/GDB/pwndbg 本地 ELF 调试、SageMath/fpylll、Npcap 实时抓包、Android 模拟器/frida-server 动态插桩、IDA/Burp 等 GUI 自动化验证、旧工具箱中部分商业/双用途软件。
- 不要安装未固定版本/未知来源的包；新增依赖必须重新验证并更新 `requirements*.txt`、`manifest.json` 与验证报告。不要提交 `.venv`、`tools/local`、`tools/downloads`、jadx/apktool 二进制或旧 `网安` 目录。

## 5. 常见问题

- **`sqlmap --version` 停在 “Press Enter to continue...”**：Windows 上 sqlmap 的交互保护；自动化时加 `--non-interactive` 或管道提供输入（如 `echo. | sqlmap --version`）。实际使用一般不需要 `--version`。
- **PowerShell 执行策略阻止 .ps1**：用 `powershell -ExecutionPolicy Bypass -File ...`。
- **dirsearch 警告 pkg_resources deprecated**：已固定 setuptools 80.9.0 使其可用；警告不影响退出码/功能。升级 setuptools 可能破坏 dirsearch，需重新验证。
- **中文路径找不到文件**：使用 `tools\local\legacy\...` junction，或 `.venv\Scripts\python.exe -X utf8`；包装器已用 ASCII 相对路径。
- **网络下载失败**：bootstrap 使用 `curl.exe --ssl-no-revoke` 并校验 SHA-256；仍失败就按报错中 URL/哈希手动下载到指定位置并校验。不要用来源不明的工具替换。
