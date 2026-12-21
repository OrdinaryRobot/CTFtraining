# 工具清单、验证记录与缺口

> 验证基线日期：2026-12-17。首轮原始输出见 [2026-12-17-tool-verification.md](verification/2026-12-17-tool-verification.md)；bkcrack 加入后的复测见 [2026-12-17-bkcrack-tool-update.md](verification/2026-12-17-bkcrack-tool-update.md)；机器可读清单见 [tooling/tools/manifest.json](../../tooling/tools/manifest.json)。
> 复现：`. .\tooling\tools\env.ps1` 后执行 `powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\verify-tools.ps1`（或直接运行 `tooling\tools\bin\ctf-verify.cmd`）。

## 1. 环境初查（动手前）

| 项目 | 发现 | 处理 |
|---|---|---|
| Python | PATH 上的 `python.exe` 是 WindowsApps 占位符（执行返回 9009），`pip` 不在 PATH | 使用本机 DSH 自带真实 CPython 3.12.14 创建仓库内 `.venv`，Python 工具都装进 `.venv` |
| Node / npm / pnpm | 未安装/不在 PATH（prompt-optimizer 源码要求 Node ^24.22.1 + pnpm 10.6.1，本机不满足） | 非 CTF 核心依赖，不安装；prompt-optimizer 只作本地参考。若确需运行其源码：参考其 `README-中文速览.md`，用 nvm 装 Node 24.22.1、corepack 启用 pnpm |
| Java | Oracle Java 17.0.12（PATH 可用） | 复用为 jadx/apktool 运行时 |
| Git | 2.33.1.windows.1 可用 | 用于版本化与发布检查 |
| WSL | `wsl.exe` 存在但无已安装发行版（提示需 `wsl --install`） | 未安装 Linux 环境；Pwn 本地调试/Sage 缺口见第 4 节 |
| Docker | 未安装 | 可选替代：Kali/Sage Docker 镜像（本机未验证） |
| 网络 | PyPI 可访问；GitHub 直连曾 TLS/连接重置（PowerShell、Git TLS 失败），`curl.exe --ssl-no-revoke` 可用但较慢 | 下载统一 `curl.exe --ssl-no-revoke` + SHA-256 校验；pip 使用 PyPI 固定版本 |
| 旧工具箱 `tooling/网安/` | 已解压的 Windows 工具包 + 1.45 GB 重复 zip；其中 `web\sqlmap-master` 缺少 `sqlmap.py`（可能被隔离/解压不完整） | 不依赖旧 sqlmap；用 PyPI 官方 `sqlmap==1.10.12` 装进 `.venv` |
| 第三方资料 | awesome-ctf、ctf-wiki-master、DeepSeek-V3、prompt-optimizer 存在 | 只作本地参考；`.gitignore` 排除，不随仓库发布 |

## 2. 本次安装/配置的工具

### 2.1 仓库内 Python 虚拟环境 `tooling/.venv/`（gitignore）

- 运行时：CPython 3.12.14 x64；重建：`powershell -ExecutionPolicy Bypass -File tooling\tools\bootstrap.ps1`。
- 直接依赖：[tooling/tools/requirements.txt](../../tooling/tools/requirements.txt)；完整锁定：[tooling/tools/requirements-lock.txt](../../tooling/tools/requirements-lock.txt)（`pip freeze`，SHA-256 `4A3B72A35274295DBB8054F34F42900533B77047AE7E175CB9B8DAB11911463A`）。
- 入口：`tooling\tools\bin\ctf-python.cmd`；`tooling\tools\env.ps1`（dot-source）把 `tooling\.venv\Scripts`、`tooling\tools\bin`、jadx、wireshark 加入当前会话 PATH。

| 方向 | 已安装并验证（版本） | 用途 |
|---|---|---|
| 通用 | requests 2.34.2、httpx 0.29.0、beautifulsoup4 4.15.0、Flask 3.1.3、PyJWT 2.15.1、cryptography 51.0.1、numpy 2.5.5 等 | HTTP 客户端/解析、本地 Web 靶场、JWT、密码原语、数值计算 |
| Web | sqlmap 1.10.12（PyPI 官方包，console script `tooling\.venv\Scripts\sqlmap.exe`） | SQL 注入检测/利用；`--version --non-interactive` → `1.10.12#pip` |
| 逆向 | capstone 6.0.0a11、keystone-engine 0.9.2、unicorn 2.1.4、pefile 2024.8.26、pyelftools 0.33、ROPgadget 7.7 | 反汇编/汇编、模拟执行、PE/ELF 解析、ROP gadget |
| Pwn | pwntools 4.15.1、ROPgadget 7.7、capstone/unicorn/pyelftools | 交互 tube、ELF/ROP、cyclic；**本地 ELF/GDB 调试未验证** |
| Crypto | pycryptodome 4.8.0、z3-solver 5.5.0.0、sympy 1.14.0、gmpy2 2.3.2、cryptography 51.0.1 | 对称/非对称、SMT、数论、大整数、现代密码 |
| 杂项/取证 | scapy 2.8.0、Pillow 13.0.0、opencv-python-headless 5.1.0.95、numpy 2.5.5 | PCAP 读写、图像/隐写、像素处理；流量解析另用 tshark |
| 移动 | androguard 4.1.4、frida 17.32.1、frida-tools 14.13.2、apkInspector 1.4.0 等 | APK/DEX 解析、Frida 动态插桩客户端 |
| 其他 | setuptools 80.9.0（dirsearch 需要 pkg_resources）、PySocks、pyopenssl、requests-ntlm、httpx-ntlm、mysql-connector-python、psycopg[binary] 等 | dirsearch 可选依赖/网络认证 |

### 2.2 下载到仓库内的二进制工具（本地，gitignore）

| 工具 | 版本 | 官方来源 | SHA-256（已校验） | 安装位置/包装器 | 验证 |
|---|---|---|---|---|---|
| jadx | 1.5.7 | https://github.com/skylot/jadx/releases/download/v1.5.7/jadx-1.5.7.zip | `1755E4242ADE71A077438723689F404079592EC7764A3A0572F98FEF94EBCBF3`（74,766,896 bytes） | `tooling/tools/local/jadx/`；`tooling\tools\bin\jadx.cmd` | `jadx --version` → `1.5.7` |
| apktool | 3.0.3 | https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar | `DBF930B076C6B9BE08D57C449CACEFC3BDD6B71EBD59B3066FC0E1F5B14F9423`（15,478,013 bytes） | `tooling/tools/local/apktool/apktool_3.0.3.jar`；`tooling\tools\bin\apktool.cmd` | `apktool --version` → `3.0.3` |
| bkcrack | 1.8.1 | https://github.com/kimci86/bkcrack/releases/download/v1.8.1/bkcrack-1.8.1-win64.zip | `B35BA316170486E827DD41BE2A771DB06C75A309E660EFC87217418149CA498A`（162,738 bytes） | `tooling/tools/local/bkcrack/bkcrack-1.8.1-win64/bkcrack.exe`（gitignore；`env.ps1` 加 PATH） | `bkcrack --version` → `bkcrack 1.8.1 - 2025-10-25`；2026-12-17 加入 |

二进制与压缩包被 `.gitignore` 排除；`tooling\tools\bootstrap.ps1` 读取 `tooling\tools\manifest.json` 中的固定 URL/哈希/大小（哈希亦在脚本内）并校验后重装。首次下载 apktool 中断，已断点续传完成并核对 SHA-256。bkcrack 为 ZipCrypto 已知明文攻击助手（zlib/libpng license），由 bootstrap 自动下载并参与 `verify-tools.ps1` 自检；分析期间曾用 Info-ZIP 3.0 的 `zip.exe`（`tooling/tools/local/infozip`，本地未纳入 bootstrap）重现 deflate 候选，最终回放脚本不依赖它。

### 2.3 直接复用旧工具箱（`tooling/网安/`，本地，gitignore）

`tooling/tools/local/legacy` 是指向旧工具箱的 junction；`tooling/tools/local/wireshark` 指向 `杂项\Wireshark`。由 `tooling\tools\bootstrap.ps1` 自动重建。本机还保留了 `legacy-web/misc/reverse/dict/encode/forward` ASCII 别名（方便手工调用；新机器可照 `bootstrap.ps1` 的扫描规则自行建立）。

| 方向 | 已有工具（入口） | 状态 |
|---|---|---|
| Web | `tooling\tools\local\legacy\web\dirsearch-master\dirsearch.py`；`tooling\tools\bin\dirsearch.cmd` | ✅ 实测 `dirsearch v0.4.3` |
| Web | `tooling\tools\local\legacy\web\BurpSuite_Pro_V2026.2\`、`AntSword-Loader-v4.0.3-win32-x64\` | 仅存在性检查；GUI 未自动验证 |
| Web | 旧 `sqlmap-master` | ❌ 缺 `sqlmap.py`；已用 PyPI sqlmap 1.10.12 替代（`tooling\tools\bin\sqlmap.cmd`） |
| 逆向 | `tooling\tools\local\legacy\逆向\IDA_Pro_v7.0_Portable\ida64.exe`（`ida64`、`idat64` 等） | 仅存在性检查（GUI/授权软件） |
| 逆向 | `tooling\tools\local\legacy\逆向\ExeinfoPe\exeinfoep.exe`、`UPX-Unpackers-master\` | 仅存在性检查 |
| 密码学 | 未发现专用本地密码学工具 | 由 `.venv` 的 pycryptodome/z3/sympy/gmpy2/cryptography 覆盖 |
| 杂项/取证 | `tooling\tools\local\wireshark\tshark.exe`（即 `legacy\杂项\Wireshark\tshark.exe`）；`tooling\tools\bin\tshark.cmd` | ✅ 实测 `TShark 4.4.8` |
| 杂项/取证 | `tooling\tools\local\legacy\杂项\CyberChef_v9.46.0\`、`Stegsolve.jar`、`010 Editor\`、Wireshark GUI | 仅存在性检查；CyberChef 为离线 HTML，可用浏览器打开 |
| 编码 | `tooling\tools\local\legacy\编码解码\CyberChef_v9.12.0\`、`Converter-zh_CN`、`Coder.exe`、`小葵多功能转换工具.exe` | 文件存在；GUI 未自动验证 |
| 字典 | `tooling\tools\local\legacy\字典相关\`（SecLists、SaiDict、弱密码、rockyou 等） | 已存在；注意体积与许可证，不入库 |
| 转发 | `tooling\tools\local\legacy\转发工具\`（frp、ew、nc、Fpipe、Fport、Htran、Lcx、Port2Port、reDuh） | 已存在；仅用于授权靶场，未自动验证 |
| 爆破 | 旧工具箱 Md5 爆破工具 | 已存在；未验证 |

> 旧工具箱中 IDA Pro 7.0 Portable、BurpSuite Pro 等可能是商业/第三方授权软件，只在本机参考，**不得提交到 GitHub**；只在隔离虚拟机中运行，注意授权与 Defender 误报。

### 2.4 配置/包装器（提交到仓库）

| 文件 | 作用 |
|---|---|
| `tooling\tools\bootstrap.ps1` | 幂等重建：找 Python/建 `.venv`、按 `tooling\tools\requirements-lock.txt` 安装、下载并 SHA-256 校验 jadx/apktool/bkcrack、创建 legacy/wireshark junction、运行 `tooling\tools\verify_core.py` |
| `tooling\tools\env.ps1` | dot-source 后设置 `CTF_ROOT`/`PYTHONUTF8` 并把 `tooling\.venv\Scripts`、`tooling\tools\bin`、jadx、wireshark、bkcrack 加入当前会话 PATH（不安装任何东西） |
| `tooling\tools\manifest.json` | 版本、来源 URL、SHA-256、验证结论、已知缺口（机器可读） |
| `tooling\tools\bin\ctf-python.cmd` | 调用仓库 `.venv` 的 Python |
| `tooling\tools\bin\sqlmap.cmd`、`dirsearch.cmd`、`jadx.cmd`、`apktool.cmd`、`tshark.cmd` | 命令包装器（ASCII 路径） |
| `tooling\tools\bin\ctf-check.cmd`、`ctf-verify.cmd` | 追加的本地便利包装：分别调用 `tooling\scripts\check_repo.py`、`tooling\scripts\verify-tools.ps1` |
| `tooling\tools\verify_core.py` | 17 项无害本地自测：pwntools cyclic、RSA-OAEP、z3、sympy、capstone、keystone、unicorn、scapy pcap 往返、Pillow、OpenCV/numpy、pyelftools/pefile 导入、AES-GCM、gmpy2、androguard、frida、Web 库 |
| `tooling\scripts\verify-tools.ps1` | 真实调用 CLI/库并检查退出码，输出 `[PASS]/[FAIL]/[INFO]` 与汇总 |
| `tooling\scripts\preflight.ps1` | 一次运行 `check_repo.py --strict` + `verify-tools.ps1`（追加的本地便利脚本） |
| `.githooks\pre-commit`、`tooling\scripts\hooks\install-hooks.ps1` | 可选本地 hook：commit 前运行 `check_repo.py --strict`；启用：`git config core.hooksPath .githooks` |

## 3. 本次实际验证结果（摘要）

- `tooling\scripts\verify-tools.ps1`（2026-12-17 基线，加入 bkcrack 后复测）：**passed=10, failed=0**（退出码 0）。通过项：venv python、python CTF libraries `SUMMARY: 17/17 passed`、sqlmap 1.10.12、dirsearch v0.4.3、tshark 4.4.8、java 17.0.12、jadx 1.5.7、apktool 3.0.3、frida CLI 17.32.1（仅客户端）、**bkcrack 1.8.1**。`[INFO]` 6 项为仅存在性检查的 GUI 工具。
- `tooling\tools\verify_core.py`：**17/17 passed**。
- 各方向核心（实测返回/行为）：
  - Web：sqlmap `1.10.12#pip`；dirsearch `v0.4.3`；requests/httpx/BeautifulSoup/Flask/PyJWT 导入通过。
  - 逆向：capstone 反汇编 `55 48 89 e5 c3` → push/mov/ret；keystone `nop; ret` → `90 c3`；unicorn 模拟 `mov rax,0x42; nop` → `0x42`；pefile/pyelftools 导入通过。
  - Pwn：`from pwn import cyclic`、`cyclic(20)`、`ROP`/`ROPgadget` 导入通过；**不含**本地 Linux 进程调试验证。
  - 密码学：RSA-OAEP 往返、AES-GCM 往返、z3 解 `x*x=49 -> 7`、sympy `factorint(360)`、gmpy2 模逆通过。
  - 杂项/取证：tshark 4.4.8；scapy `wrpcap/rdpcap` 往返；Pillow 图片读写；OpenCV 灰度转换；bkcrack 1.8.1（ZipCrypto 已知明文助手，版本自检通过）。
  - 移动：jadx 1.5.7；apktool 3.0.3；frida CLI 17.32.1；androguard 导入通过。
  - 底座：Java 17.0.12、git 2.33.1、Python 3.12.14。
- 说明：scapy 运行时有 `No libpcap provider available` 警告；离线 pcap 读写已通过，实时嗅探需 Npcap。GUI 工具仅存在性检查；旧工具包来源/许可未经审计，只作本机参考。

## 4. 无法安装 / 未验证项与手动步骤

以下不属于已通过验证的承诺；用到前按步骤补齐，并在 `experience/docs/verification/` 记录结果。

### 4.1 WSL2 / Ubuntu（Pwn 本地 ELF、gdb+pwndbg；SageMath）
- 原因：本机 `wsl.exe` 无已安装发行版；安装需管理员权限/重启，本次未执行。Docker 未安装。
- 手动步骤（管理员 PowerShell，需确认系统支持虚拟化）：
  ```powershell
  wsl --install -d Ubuntu
  # 重启并按提示创建 Linux 用户后进入 Ubuntu：
  sudo apt update
  sudo apt install -y python3 python3-pip python3-venv gdb gdb-multiarch file binutils binwalk
  python3 -m pip install --user pwntools ropgadget
  git clone https://github.com/pwndbg/pwndbg ~/pwndbg
  cd ~/pwndbg && ./setup.sh
  ```
- 使用：把待分析 ELF 放在仓库 `memory/data/raw/<split>/<category>/<challenge_id>/`（Windows 路径 `/mnt/d/Github/CTFtraining/memory/data/raw/...`），在 WSL 内 `gdb -q ./pwn` 与 `python3 exp.py`。Windows 的 pwntools 可用于远程 `remote()`、cyclic、ELF/ROP 解析。
- 替代：`docker run --rm -it -v ${PWD}:/work -w /work kalilinux/kali-rolling bash` 后安装 pwntools/gdb（本机无 Docker，未验证）。
- **状态：未验证；未补齐前不要把本地 ELF/GDB 调试标记为已通过。**

### 4.2 SageMath / fpylll（格密码、部分密码学）
- 原因：Windows 原生安装困难；本机无 WSL/Docker，未安装。
- 替代：z3/sympy/gmpy2/pycryptodome 已覆盖基础 RSA、AES、数论、SMT；高级格密码需 SageMath。
- 手动步骤：WSL Ubuntu `sudo apt install -y sagemath`，或 `docker run --rm -it sagemath/sagemath:latest`；脚本 `from sage.all import *`。也可在 WSL `pip install fpylll cysignals`（需编译工具链）。
- **状态：未验证，作为知识缺口记录。**

### 4.3 Npcap（Windows 实时抓包/Scapy sniff）
- 原因：Npcap 需管理员安装驱动，本次未安装。tshark 离线 PCAP 分析、scapy pcap 读写已通过。
- 手动：管理员运行 Npcap 官方安装器（https://npcap.com/#download，勾选 WinPcap API 兼容）；之后 `tshark -D` 查看接口、`tshark -i <iface>` 抓包、Scapy `sniff()` 可用。
- **状态：live capture 未验证。**

### 4.4 Android 动态调试（Frida / adb / 模拟器）
- 现状：frida 客户端 17.32.1 与 frida-tools 14.13.2 CLI 已验证；androguard/jadx/apktool 可做静态分析。
- 缺口：无 Android SDK/adb/模拟器；无 frida-server；动态插桩需要目标设备/模拟器（仅用公开 CTF APP 或自建 APP）。
- 手动步骤（授权靶场）：安装 Android Studio + 模拟器（或真机 USB 调试）；`adb devices` 确认；从 Frida 官方 Release 下载与客户端版本匹配的 `frida-server`（按设备架构），`adb push ... /data/local/tmp/`，在 root 模拟器/授权设备上启动 `frida-server`，`frida-ps -U` 验证。
- **状态：动态调试未验证；只完成客户端/静态工具验证。**

### 4.5 binwalk / angr / checksec 等可选工具
- 未安装（不影响本次验证）；取证可先用 tshark/CyberChef/Wireshark/`010 Editor`；需要时 WSL `apt install -y binwalk` 或 `tooling\.venv\Scripts\python.exe -m pip install angr`（体积大、未验证）。
- pwntools 自带 ELF/ROP；checksec 可用 pwntools 功能或在 WSL 安装（未验证）。
- 新增任何依赖后：更新 `tooling/tools/requirements.txt` / `tooling/tools/requirements-lock.txt` / `tooling/tools/manifest.json`（SHA-256），重跑 `verify-tools.ps1` 并更新 `experience/docs/verification/` 报告。

### 4.6 GUI 工具
- 需要桌面会话手动启动；IDA Pro 7.0 Portable、Burp Suite Pro 等来自旧工具箱，可能涉及商业授权/兼容性，不能自动验证，也**不能入库**。CyberChef 是离线 HTML；Wireshark/010 Editor/Stegsolve 仅做存在性检查。

## 5. 手工复现环境（若不用 bootstrap 脚本）

```powershell
cd D:\Github\CTFtraining
# 使用真实 Python 3.12 x64；本机可由 DSH 运行时提供，重建时可用 -PythonExe 指定
python -m venv tooling\.venv
. .\tooling\tools\env.ps1
.\tooling\.venv\Scripts\python.exe -m pip install -r tooling\tools\requirements.txt
.\tooling\.venv\Scripts\python.exe -m pip freeze > tooling\tools\requirements-lock.txt   # 或直接使用已锁定文件
# jadx/apktool 固定 URL、SHA-256 见 tooling/tools/manifest.json 与 experience/docs/TOOLS 第 2.2 节
powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\verify-tools.ps1
```

Linux/macOS：`python3.12 -m venv tooling/.venv && tooling/.venv/bin/pip install -r tooling/tools/requirements.txt`；jadx/apktool 需 JDK 17 并加入 PATH；`.cmd` 包装器要换成原生命令；未在 Linux/macOS 实测。

## 6. 工具使用准确率如何记录

在 session 的 `tool-log.jsonl` 中，每次调用写 `ts`、`step`、`tool`、`purpose`、`outcome`、`hypothesis_id`，推荐写 `command`、`exit_code`、`duration_ms`、`artifact`、`output_summary`。复盘时由记录者/验证员标注有效性；指标定义见 [TRAINING_SYSTEM.md](TRAINING_SYSTEM.md)（工具使用准确率、失败复盘、经验复用率等）。工具缺失/报错也是数据：`outcome` 记 `error/timeout/no_result`，如实保留。
