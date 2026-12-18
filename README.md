# CTF Training Workspace

一个用于 CTF 做题训练的公开工作区：用统一模板记录每次做题，把工具调用、失败原因、复盘经验和验证证据沉淀为可检索、可复现、可评测的数据。

它适合想学习 CTF、复盘解题过程，或研究「AI Agent 如何做 CTF」的读者。仓库只面向公开 CTF、自建靶场和已获授权的环境，不包含真实漏洞利用或未授权攻击目标。

## 项目目标

- 积累可复用的 Web、Reverse、Pwn、Crypto、Misc/Forensics、Mobile 等方向解题经验；
- 用统一模板保存训练记录、技巧、失败复盘和评测结果；
- 通过可复现的脚本与环境，让「一次做题」变成可持续使用的训练数据；
- 用数据规范、评测和协作流程，逐步度量能力提升。

## 内容概览

| 目录 | 内容 |
|---|---|
| [experience/](experience/) | 方法、规范、复盘、技巧、失败案例、验证报告和备赛手册 |
| [tooling/](tooling/) | 工具链、环境脚本、训练模板、配置与本地工具 |
| [memory/](memory/) | 训练会话、工具日志、评测记录、题目元数据与索引 |
| [project-docs/](project-docs/) | [完整说明](project-docs/README.md)与训练记录体系说明 |
| [references/](references/) | 第三方 CTF Wiki 与 awesome-ctf 参考资料（本地保留，不推送） |
| 根目录 | [AGENT.md](AGENT.md)、[CONTRIBUTING.md](CONTRIBUTING.md)、[CHANGELOG.md](CHANGELOG.md)、[LICENSE](LICENSE) 等项目文档 |

## 快速开始

在仓库根目录、Windows PowerShell 中执行：

```powershell
# 重建/复用工具环境（首次或依赖缺失时）
powershell -NoProfile -ExecutionPolicy Bypass -File tooling\tools\bootstrap.ps1

# 让当前会话启用工具与 Python 环境
. .\tooling\tools\env.ps1

# 工具自检；仓库检查可使用：ctf-python tooling\scripts\check_repo.py --strict
powershell -NoProfile -ExecutionPolicy Bypass -File tooling\scripts\verify-tools.ps1
```

然后阅读 [AGENT.md](AGENT.md) 与 [项目完整说明](project-docs/README.md)，按模板开始记录一次训练。环境需要 Python 3.12 x64、JDK 17（工具细节与验证方式见 [TOOLS.md](experience/docs/TOOLS.md)）。完整说明还包含已安装/已配置工具清单、GitHub 发布说明、训练数据规范与科学训练方案；如与本页有差异，以完整说明和仓库现有配置为准。

日常刷题默认 **Fast Mode**（最小记录、关键脚本与关键死胡同）；高价值题、复赛模拟和正式入库用 **Full Mode**。同一假设/同类 payload 连续失败 3 次或连续 3 条命令无新信息增量时，按 `AGENT.md` 第 2.5 节停手。`tooling/scripts/ai/` 提供公开/授权 AI 安全靶场的 payload 变体、多轮测试、输出判定轻量脚本，见 [使用说明](tooling/scripts/ai/README.md)。

## AI 刷题训练网站（可补充）

以下清单及阶段备注由需求方于 2026-12-17 提供，仅作训练选题参考；网站内容、可用性与收费情况以实际页面为准。

| 方向 | 网站 | 链接 | 阶段 / 备注 |
|---|---|---|---|
| AI 安全（主攻·唯一中级方向） | Gandalf 网页版 | https://gandalf.lakera.ai | 入门；prompt injection 8 关 |
| AI 安全（主攻·唯一中级方向） | TSecBench | https://tsecbench.zc.tencent.com | 入门~普及；腾讯靶场，贴长城杯 |
| AI 安全（主攻·唯一中级方向） | PortSwigger LLM | https://portswigger.net/web-security/llm-attacks | 普及；LLM 攻击实战 |
| AI 安全（主攻·唯一中级方向） | Crucible | https://crucible.dreadnode.io | 普及~提高；模型反演/对抗样本 |
| 密码/Misc（次主攻） | CTFHub | https://www.ctfhub.com | 入门；技能树手把手 |
| 密码/Misc（次主攻） | BugKu | https://ctf.bugku.com | 入门；老牌题量大 |
| 密码/Misc（次主攻） | BUUCTF | https://buuoj.cn | 普及~提高；必刷，历年真题 |
| 密码/Misc（次主攻） | CTF Wiki | https://ctf-wiki.org | 查资料；原理速查（本地已克隆） |
| Web（有空再刷） | 攻防世界 | https://adworld.xctf.org.cn | 入门~普及；XCTF 官方 |
| Web（有空再刷） | NSSCTF | https://www.nssctf.cn | 普及~提高；按知识点筛选 |
| Web（有空再刷） | PortSwigger | https://portswigger.net/web-security | 入门~普及；Web 权威免费课 |
| Web（有空再刷） | CTFshow | https://ctf.show | 入门~普及；Web 题多（部分收费） |
| PWN/逆向（比赛不碰，长线练） | pwn.college | https://pwn.college | 提高~省选；PWN 系统化 |
| PWN/逆向（比赛不碰，长线练） | 看雪论坛 | https://bbs.kanxue.com | 提高；逆向资料库 |
| PWN/逆向（比赛不碰，长线练） | 吾爱破解 | https://www.52pojie.cn | 提高；逆向实战 |

## 原工具、资料来源与致谢

仓库中可确认的原仓库链接如下（来自工具清单、bootstrap 配置或第三方目录的 README）。**请支持原作者**：这些工具和资料归各自作者/社区所有，请到原仓库了解许可证、关注项目、反馈问题或参与贡献。

| 项目 | 在本仓库中的位置 / 关系 | 原仓库链接 |
|---|---|---|
| jadx | `tooling/tools/local/jadx/`（bootstrap 下载） | https://github.com/skylot/jadx |
| Apktool | `tooling/tools/local/apktool/`（bootstrap 下载） | https://github.com/iBotPeaches/Apktool |
| bkcrack | `tooling/tools/local/bkcrack/`（bootstrap 下载） | https://github.com/kimci86/bkcrack |
| Prompt Optimizer | `tooling/prompt-optimizer/`（本地参考资料） | https://github.com/linshenkx/prompt-optimizer |
| CTF Wiki | `references/ctf-wiki-master/`（本地参考资料） | https://github.com/ctf-wiki/ctf-wiki |
| awesome-ctf | `references/awesome-ctf/`（本地参考资料） | https://github.com/apsdehal/awesome-ctf |
| pwndbg | `experience/docs/TOOLS.md` 手动安装建议（当前未随仓库提供） | https://github.com/pwndbg/pwndbg |

题解与题源引用还包括：Lightsocks 公开源码 fork（https://github.com/leecade/lightsocks）与 Real World CTF 6th 官方题目归档（https://github.com/chaitin/Real-World-CTF-6th-Challenges）。

其它 pip 依赖及旧版 Windows 工具包的来源未在仓库中逐一登记，**原仓库链接待补充/需确认**；请以各官方包页面或 `tooling/tools/requirements*.txt` 为准。部分第三方资料在本地保留但被 `.gitignore` 排除，不在 GitHub 仓库中分发；其版权与许可证归原作者。

## 贡献指南

- 想补充训练记录、经验、技巧或工具，请先读 [AGENT.md](AGENT.md) 和 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 提交前运行 `ctf-python tooling\scripts\check_repo.py --strict`；仓库检查依赖 Python 3.12（见 `.github/workflows/`）。
- 不要提交明文 flag、密钥、个人隐私、真实靶标地址、未授权数据或题目大二进制。

## 许可证

本仓库原创内容采用 [MIT License](LICENSE)。第三方资料、工具及其二进制归各自作者和许可证所有。
