# 2026-12-17 工具验证基线

> 目录迁移说明（2026-12-20 补注）：本报告写于工作区目录重构之前，原始输出与当时路径保留原样；文中 `tools/`、`scripts/`、`data/`、`training/` 对应当前的 `tooling/tools/`、`tooling/scripts/`、`memory/data/`、`memory/training/`，下方命令与链接已按当前布局更新。

- 环境：Windows x64，PowerShell 5.1，仓库 `D:\Github\CTFtraining`
- 命令：`powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\verify-tools.ps1`
- 退出码：0
- 结果：**passed=9, failed=0**；另 6 项 `[INFO]` 为仅存在性检查的 GUI 工具
- Python 库自测：`tooling\tools\verify_core.py` → **17/17 passed**（由上面的验证脚本调用）
- 依赖锁定：`tooling\tools\requirements-lock.txt` SHA-256 `4A3B72A35274295DBB8054F34F42900533B77047AE7E175CB9B8DAB11911463A`
- 工具清单与缺口说明：[docs/TOOLS.md](../TOOLS.md)；机器可读记录：[tooling/tools/manifest.json](../../../tooling/tools/manifest.json)

## 原始输出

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
[INFO] exists (not launched/verified): tools\local\legacy\web\BurpSuite_Pro_V2026.2
[INFO] exists (not launched/verified): tools\local\legacy\逆向\IDA_Pro_v7.0_Portable\ida64.exe
[INFO] exists (not launched/verified): tools\local\legacy\逆向\ExeinfoPe\exeinfope.exe
[INFO] exists (not launched/verified): tools\local\legacy\杂项\010 Editor
[INFO] exists (not launched/verified): tools\local\legacy\杂项\CyberChef_v9.46.0
[INFO] exists (not launched/verified): tools\local\legacy\杂项\Stegsolve.jar
SUMMARY: passed=9 failed=0
```

## 覆盖方向对应关系

| 方向 | 已实测项 | 备注 |
|---|---|---|
| Web | sqlmap 1.10.12；dirsearch v0.4.3；Web Python 库（在 17 项自测内） | 旧 `sqlmap-master` 缺入口，用 PyPI 官方包替代 |
| 逆向 | 17 项自测中的 capstone 反汇编、keystone 汇编、unicorn 模拟执行、pefile/pyelftools 导入 | IDA/ExeinfoPE 仅存在性检查 |
| Pwn | 17 项自测中的 pwntools `cyclic(20)`、ROP/ROPgadget 导入 | WSL/GDB/pwndbg 本地 ELF 调试 **未验证** |
| 密码学 | 17 项自测中的 RSA-OAEP、AES-GCM、z3、sympy、gmpy2 | SageMath/fpylll 未安装，见手动步骤 |
| 杂项/取证 | tshark 4.4.8；自测中的 scapy pcap 往返、Pillow、OpenCV/numpy | Npcap 实时抓包未验证；GUI 工具仅存在性检查 |
| 移动安全 | jadx 1.5.7、apktool 3.0.3、frida CLI 17.32.1、androguard 导入 | 真机/模拟器动态调试未验证 |

## 未验证项与阻断说明

以下项目**没有**被声明为已验证，按 [experience/docs/TOOLS.md](../TOOLS.md) 第 4 节手动安装后才可用于实际训练与报告：

1. WSL2/Ubuntu + GDB/pwndbg（Pwn 本地 ELF 调试）——本机无 WSL 发行版、无 Docker。
2. SageMath/fpylll（高级格密码）——Windows 原生未安装。
3. Npcap 实时抓包（tshark/Wireshark/Scapy live）——未安装驱动；离线 PCAP 已通过。
4. Android 模拟器/adb/frida-server 动态插桩——仅客户端与静态工具已验证。
5. IDA Pro 7.0 Portable、Burp Suite Pro、010 Editor、CyberChef GUI 等——仅检查文件存在，未无头运行/验证授权。
6. binwalk/angr/checksec 等可选工具未安装。

> `tooling\tools\bootstrap.ps1` 重建 `.venv`/下载工具/创建 junction 的完整路径未在本机从零重跑（因为环境已存在）；已实际验证的是当前环境的安装、校验和 `verify-tools.ps1` 执行结果。首次在新机器运行 bootstrap 时请重新执行验证并更新本目录。
