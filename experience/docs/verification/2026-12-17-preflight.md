# 2026-12-17 发布前基线（本地）

> 目录迁移说明（2026-12-20 补注）：本报告写于工作区目录重构之前，历史计数、忽略清单与原始输出保留原样；文中 `tools/`、`scripts/`、`data/`、`training/` 对应当前的 `tooling/tools/`、`tooling/scripts/`、`memory/data/`、`memory/training/`，下方命令与文档引用已按当前布局更新。

- 环境：Windows x64，PowerShell 5.1；仓库根 `D:\Github\CTFtraining`
- Git：已初始化 `main` 分支；本地提交（不包含远端 URL 与凭据）；尚未添加 remote / 尚未 push。
- 已暂存/提交的文件数：90（仅原创文本、模板、脚本与锁定文件；不含第三方目录/大二进制/密钥）
- 单文件最大：约 16 KB（README.md），远低于 GitHub 限制。

## 执行的命令与结果

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\preflight.ps1
```

结果：

```text
repository check: RESULT: PASS | errors=0 warnings=0 strict=True
tool verification: SUMMARY: passed=9 failed=0
PREFLIGHT: PASS (repository checks and tool verification both passed)
```

等价分步命令（见 `experience/docs/GITHUB_RELEASE.md` 与 `tooling/scripts/preflight.ps1`）：

```powershell
. .\tooling\tools\env.ps1
ctf-python tooling\scripts\check_repo.py --strict
powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\verify-tools.ps1
```

## 忽略边界确认

以下本地目录经 `git check-ignore` 确认被忽略，未进入暂存区：`.venv/`、`tools/local/`、`tools/downloads/`、`data/raw/`、`data/quarantine/`、`.private/`、`网安/`、`awesome-ctf/`、`ctf-wiki-master/`、`DeepSeek-V3/`、`prompt-optimizer/`。

## 未验证项与发布限制（不阻断当前文本仓库的本地基线，但相关能力不可声称已验证）

1. WSL2/GDB/pwndbg 本地 ELF 动态调试（本机无 WSL 发行版/Docker）——按 `experience/docs/TOOLS.md` 第 4 节安装后再验证。
2. SageMath/fpylll、Npcap 实时抓包、Android 模拟器/adb/frida-server 动态插桩。
3. IDA Pro / Burp Suite 等 GUI（仅存在性检查）与旧工具箱中商业/第三方软件的授权状态。
4. 远端 GitHub Actions 尚未运行（首次 push 后需查看 Actions 结果）；本地已运行等价标准库 `check_repo.py --strict`。
5. `tooling/tools/bootstrap.ps1` 的从零重建路径未在本机清空 `.venv` 后重跑；已实际验证当前环境安装、哈希校验、Python 自测和 `verify-tools.ps1`。

需要阻断 push 的情况与处理流程见 [experience/docs/GITHUB_RELEASE.md](../GITHUB_RELEASE.md)。
