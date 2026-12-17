# CTF Training Workspace

> 一个可持续迭代、可复现、可协作的 CTF 做题模型（Agent）训练工作区。
> 目标不是只拿到一次 flag，而是把每次做题变成**可检索的训练数据、可复用的经验和可度量的能力提升**。

## 1. 项目目标

训练一个强大的 CTF 做题模型，使其具备：

1. 覆盖 Web、Reverse、Pwn、Crypto、Misc/Forensics、Mobile 等方向的解题能力；
2. 规范的选题、分析、尝试、验证、复盘和归档习惯；
3. 在受限时间与工具条件下独立制定策略、调用工具、识别失败原因的能力；
4. 将个人经验沉淀为团队可复用资产，并通过评测证明能力确实在提升。

本仓库同时是一个**数据规范 + 模板库 + 工具环境 + 协作流程**，不包含任何真实漏洞利用或未授权攻击目标。

## 2. 当前目录结构

```text
.
├── README.md                     # 本文件：总入口
├── AGENT.md                      # AI Agent 每次训练必须遵循的执行手册
├── CONTRIBUTING.md               # 贡献流程、分支/提交/评审规范
├── LICENSE                       # 本仓库原创内容的许可证（MIT）
├── CHANGELOG.md                  # 工作区本身的版本变更
├── docs/
│   ├── TRAINING_SYSTEM.md        # 题目分级、数据切分、失败复盘、指标、协作流程
│   ├── TOOLS.md                  # 工具清单、验证结果、缺口与手动安装步骤
│   ├── GITHUB_RELEASE.md         # 发布前检查清单、隐私清理、许可证说明
│   ├── COMPLIANCE.md             # 合法合规与安全研究边界
│   ├── RELATED_WORK.md           # 相关前人工作与参考链接
│   └── verification/             # 工具验证留档
├── training/
│   ├── README.md                 # 训练记录体系的使用说明
│   ├── templates/                # 单次记录、经验、技巧、失败、评测、工具日志模板
│   ├── sessions/                 # 单次训练记录（按年/月归档）
│   ├── experiences/              # 复盘型经验总结（可跨题复用）
│   ├── techniques/               # 方法/技巧库（稳定、通用、可验证）
│   ├── failures/                 # 失败案例库
│   └── evaluations/              # 周期评测记录
├── data/
│   ├── README.md                 # 数据集规范与 split 规则
│   ├── schema/challenge.schema.json
│   ├── templates/challenge.json  # 题目元数据模板
│   ├── splits/{train,validation,test}/<category>/  # 主方案：先 split，再按题型分桶
│   ├── index/                    # 总索引（challenges.csv）与评测结果索引
│   └── raw/、quarantine/         # 本地题目附件/隔离区（不纳入 Git）
├── scripts/
│   ├── new_session.py            # 用模板创建一次标准训练记录
│   ├── check_repo.py             # 仓库质量/隐私/大文件/敏感信息检查
│   └── verify-tools.ps1          # 六方向工具链一键自检
├── tools/
│   ├── bootstrap.ps1             # 重建本机环境（幂等）
│   ├── env.ps1                   # 当前 PowerShell 会话激活环境
│   ├── verify_core.py            # Python 依赖功能自检
│   ├── manifest.json             # 工具版本/来源/SHA-256/验证状态
│   ├── requirements.txt          # 直接依赖
│   ├── requirements-lock.txt     # 完整锁定版本
│   ├── bin/                      # ctf-python / sqlmap / jadx / apktool 等命令包装
│   └── local/、downloads/        # 本地下装工具（已忽略，不推送）
└── .github/                      # CI、PR 模板与 issue 模板
```

工作区里还有以下**本地参考资料**（来自原有文件，不属于本仓库推送内容，已在 `.gitignore` 中忽略）：

| 目录 | 内容 | 是否推送 |
|---|---|---|
| `awesome-ctf/` | CTF 资源导航清单 | 否（保留第三方原始许可证） |
| `ctf-wiki-master/` | CTF Wiki 文档（主要位于 `docs/zh-tw`） | 否 |
| `DeepSeek-V3/` | DeepSeek-V3 官方仓库（无权重） | 否 |
| `prompt-optimizer/` | 提示词优化工具源码，含 134 MB 安装包 | 否 |
| `网安/` | 约 3.5 GB 的旧版 Windows 安全工具包及压缩包 | 否 |

> 这些目录体积大、部分为双用途二进制或第三方版权内容，**不要** `git add -f`。需要在新机器上使用旧工具包时，请自行从合法来源获取到相同位置。

## 3. 已安装/已配置工具清单

完整版本、路径、哈希、验证命令与缺口说明见 [docs/TOOLS.md](docs/TOOLS.md)；机器可读记录见 [tools/manifest.json](tools/manifest.json)。

| 方向 | 核心工具（已验证） | 用途与说明 |
|---|---|---|
| **Web** | `sqlmap 1.10.12`（PyPI 安装进 `.venv`）、`dirsearch 0.4.3`（旧工具包，CLI 验证通过） | SQL 注入检测、目录枚举；另配 requests / httpx / BeautifulSoup / Flask / PyJWT；旧包另有 Burp Suite Pro（GUI，未做无头验证） |
| **逆向** | `capstone 6.0.0a11`、`keystone-engine 0.9.2`、`unicorn 2.1.4`、`pefile`、`pyelftools` | 反汇编/汇编/模拟执行/二进制解析，均通过本地功能测试；旧包另有 IDA Pro 7.0 Portable、ExeinfoPe、UPX 脱壳工具 |
| **Pwn** | `pwntools 4.15.1`、`ROPgadget 7.7`、`pyelftools`、`capstone` | `cyclic`、ELF/ROP 导入通过；Windows 下可做远程交互，本地 ELF 动态调试需 WSL2/Linux（见缺口） |
| **密码学** | `pycryptodome 4.8.0`、`z3-solver 5.5.0.0`、`sympy 1.14.0`、`cryptography 51.0.1`、`gmpy2 2.3.2` | RSA-OAEP 往返、Z3 求解、AES-GCM 往返、模逆等测试通过 |
| **杂项/取证** | `tshark 4.4.8`（旧工具包，版本验证通过）、`scapy 2.8.0`、`Pillow 13.0.0`、`numpy`、`opencv-python-headless`、`gmpy2`、`bkcrack 1.8.1`（ZipCrypto 已知明文） | PCAP 读写、图像读写、数值计算、ZIP 已知明文攻击测试通过；另配 Wireshark / CyberChef / Stegsolve / 010 Editor（GUI） |
| **移动安全** | `jadx 1.5.7`、`apktool 3.0.3`（下载到 `tools/local`，源码级工具）、`androguard 4.1.4`、`frida 17.32.1`、`frida-tools 14.13.2` | APK 反编译/解包/解析/Frida 客户端；要求系统 Java 17（已具备并验证） |
| 通用 | Python `3.12.14`（`.venv`）、Git、Java `17.0.12`、PowerShell 5.1 | 环境支撑 |

**已知缺口（未安装，已在 [docs/TOOLS.md](docs/TOOLS.md) 记录替代方案与手动步骤）**：

- WSL2/Linux 发行版、Docker 本机均不可用，因此本地 ELF 运行、GDB/pwndbg、SageMath、ADB/Android 模拟器未验证；Pwn 本地调试、Sage 相关大数/格密码题需要先按文档安装 WSL2，或改用远程 Linux 主机。
- Burp Suite / IDA / Wireshark / 010 Editor 等 GUI 工具只确认了文件存在，没有做无头自动化验证。

> 说明：本机 `.venv` 使用当前运行时提供的 Python 3.12 创建；`.venv/`、`tools/local/`、`tools/downloads/` 均不入库。新机器运行 `tools\bootstrap.ps1`（或按文档手动）即可重建依赖。

## 4. 快速开始

### 4.1 复现/激活环境（Windows PowerShell）

```powershell
# 在仓库根目录执行；第一次或依赖缺失时运行（幂等）
powershell -ExecutionPolicy Bypass -File tools\bootstrap.ps1

# 让当前 PowerShell 会话生效（把 .venv 与工具目录加入 PATH）
. .\tools\env.ps1

# 快速自检
ctf-python tools\verify_core.py
powershell -ExecutionPolicy Bypass -File scripts\verify-tools.ps1
```

如果系统禁止执行 `.ps1`：使用 `powershell -ExecutionPolicy Bypass -File <脚本>`，或直接用
`.\.venv\Scripts\python.exe` 调用 Python 脚本。

`bootstrap.ps1` 会创建/复用 `.venv`、按 `tools/requirements-lock.txt` 安装锁定依赖、下载并校验
`jadx 1.5.7`、`apktool 3.0.3` 与 `bkcrack 1.8.1`、为现有旧工具包创建 `tools/local/legacy` 联接并运行自检。
Python 解释器可用 `-PythonExe` 显式指定；需要 Python 3.12 x64 与 JDK 17。

手动重建（新机器无网/无脚本时）：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tools\requirements-lock.txt
# jadx / apktool 的固定 URL、SHA-256 与校验步骤见 docs/TOOLS.md
```

### 4.2 开始一次训练

```powershell
. .\tools\env.ps1
ctf-python scripts\new_session.py --platform picoCTF --category web `
  --slug my-first-challenge --split train --difficulty D2 --title "示例题目标题"
# 按生成目录中的 record.md 模板填写；tool-log.jsonl 每行记录一次工具调用
ctf-python scripts\check_repo.py --strict
```

新 Agent 或协作者请先阅读 [AGENT.md](AGENT.md)、[training/README.md](training/README.md) 和
[docs/TRAINING_SYSTEM.md](docs/TRAINING_SYSTEM.md)，再开始做题。

## 5. 训练数据、经验与命名规范

| 资产 | 位置 | 命名规范 |
|---|---|---|
| 单次训练记录 | `training/sessions/<YYYY>/<MM>/<session_id>/` | `session_id = YYYYMMDD-<platform>-<category>-<slug>`，例如 `20261217-picoctf-web-ezsql`；目录内固定含 `record.md`、`tool-log.jsonl`、`scripts/`、`artifacts/` |
| 经验总结 | `training/experiences/<category>/<EXP-id>.md` | `EXP-YYYYMMDD-<slug>`，必须回链 `session_id`，一题可多篇但不可与模板同名 |
| 方法/技巧 | `training/techniques/<category>/<slug>.md` | 稳定小写英文短横线 slug，如 `rsa-small-e-is-not-encryption`；状态用 `draft/verified/deprecated` |
| 失败案例 | `training/failures/<category>/<FAIL-id>.md` | `FAIL-YYYYMMDD-<slug>`，与失败分类标签对应 |
| 评测记录 | `training/evaluations/<EVAL-id>.md` | `EVAL-YYYYMMDD-<scope>`，如 `EVAL-20261231-weekly` |
| 题目元数据 | `data/splits/<split>/<category>/<challenge_id>/challenge.json` 与 `data/index/challenges.csv` | `challenge_id = <platform>-<year>-<category>-<slug>`；只提交元数据，不提交题目二进制/原题全文 |
| 本地题目附件 | `data/raw/<split>/<category>/<challenge_id>/` | 被忽略；必须在元数据里记录来源、许可、SHA-256、大小 |

规则要点（完整版见 [training/README.md](training/README.md) 与 [docs/TRAINING_SYSTEM.md](docs/TRAINING_SYSTEM.md)）：

- **split 优先、再按题型分桶**是主方案；`test` 为锁定评测集，不用于提示词调参或训练；同一赛事/同源变体必须同组，禁止跨 split 泄漏。
- 每道题必须记录：来源、题型、难度、初始思路、工具调用、失败原因、最终解法、耗时、可复用经验、是否使用提示/writeup、flag 验证证据。
- **不保存明文 flag**：只保存 `flag_sha256`、提交验证结果与必要截图（脱敏）；原始 flag/凭据放本地 `.private/`（忽略）。
- 历史训练记录**只追加、不改写**；修订使用 `## Addendum` 或在同目录新增带日期的补充文件，并由 Git 历史留痕。
- 一次做题建议一个分支/一个 PR：`session/<session_id>`；不要在同一 PR 混入多道题的记录。

## 6. 贡献指南（摘要）

1. 从 `main` 拉分支：`session/<id>`、`exp/<slug>`、`technique/<slug>`、`tools/<name>`、`docs/<slug>`、`fix/<issue>`。
2. 只提交文本记录：训练记录必须包含可复现命令/脚本与验证证据；新增技巧要有来源、验证条件、失效条件。
3. 提交前运行 `ctf-python scripts\check_repo.py --strict`；CI 会对每个 PR 再跑一次。
4. PR 需至少 1 名协作者评审；涉及测试集、指标、模板 schema、工具锁定的改动需要维护者复审。
5. 不提交：密钥、token、cookie、个人隐私、真实靶标地址、未授权获取的数据、题目大二进制、明文 flag、未验证的“猜测式结论”。
6. 提交信息使用 `<type>: <summary>`，如 `session: add 20261217-picoctf-web-ezsql`、`exp: add union-based-sqli-payload-recap`、`technique: add rsa-small-e-root`。

完整流程、评审清单和冲突处理见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 7. GitHub 发布说明

当前仓库**已准备好发布，但未添加远端、未推送**。发布前必须执行：

```powershell
. .\tools\env.ps1
ctf-python scripts\check_repo.py --strict   # 必需：结构/大文件/敏感信息/隐私模式检查
git status --short                          # 确认没有意外文件
git ls-files | Measure-Object               # 确认被跟踪文件数量与预期一致
```

检查器会阻断：必需文件缺失、被 `.gitignore` 排除的大目录进入 Git 跟踪、敏感文件/凭据/私钥模式、
疑似 flag 明文、个人绝对路径、超过阈值的大文件、空/坏模板等。阈值与规则见
[docs/GITHUB_RELEASE.md](docs/GITHUB_RELEASE.md)。

- **会推送**：README、AGENT、docs、training、data 元数据与模板、scripts、tools 的文本配置/锁定文件/包装脚本、`.github`。
- **不会推送**：`.venv/`、`tools/local/`、`tools/downloads/`、`data/raw/`、`data/quarantine/`、`.private/`、原有五个大目录（`awesome-ctf/`、`ctf-wiki-master/`、`DeepSeek-V3/`、`prompt-optimizer/`、`网安/`）以及常见二进制/压缩包/密钥/日志。
- **敏感信息**：真实 token、Cookie、`Authorization` 头、私钥、`.env`、`.netrc`、个人邮箱/手机号/身份证号、带用户名的截图都不得提交；工具日志写入前要脱敏。一旦误提交，仅删除文件不够，必须轮换凭据并用 `git filter-repo`/BFG 清理历史。
- **大文件**：GitHub 单文件硬上限 100 MB；本仓库建议单文件 ≤ 5 MB、总仓库 ≤ 50 MB。题目附件只通过 `challenge.json` 记录来源/哈希，不能直接推二进制；不要用 Git LFS 存未授权题目。
- **许可证**：本仓库原创文档/模板/脚本为 MIT（见 [LICENSE](LICENSE)）。第三方目录不入库，仍受其各自许可证约束；引用 CTF Wiki 等 CC BY-NC-SA 内容需遵守署名-非商业-相同方式共享；不要搬运他人 writeup。
- **合法合规**：仅面向公开 CTF、自建靶场与获得明确授权的环境；遵守《网络安全法》《数据安全法》《个人信息保护法》等适用法律法规。详见 [docs/COMPLIANCE.md](docs/COMPLIANCE.md)。

逐项可勾选清单、命令和“发现问题时如何阻断发布”见 [docs/GITHUB_RELEASE.md](docs/GITHUB_RELEASE.md)。

## 8. 科学训练方案（摘要）

更系统的方案在 [docs/TRAINING_SYSTEM.md](docs/TRAINING_SYSTEM.md)，核心约定：

- **题型分桶**：`web / reverse / pwn / crypto / forensics / misc / mobile`（扩展：`blockchain / osint`）；难度 **D1–D5**。
- **数据三切分**：`train / validation / test` 按来源/赛事/变体分组，避免数据泄漏；同时记录类别、难度、来源等分层配额。主方案是先 split 再按 category 分桶目录；`data/index/challenges.csv` 作为辅助检索索引。
- **每次训练必留痕**：`record.md` + `tool-log.jsonl` + 可复现脚本/证据；对应 `experience`、`technique` 与 `failure` 记录。
- **失败复盘**：固定失败分类（读题、知识、假设固着、工具、环境、验证、时间、提示依赖），用 5 Whys + 反事实问题，周期性复现。
- **评测指标**：解题成功率、平均/中位耗时、工具使用准确率、经验复用率、提示依赖度、验证/可复现通过率、按类别与难度加权得分；同时报告样本量，避免小样本过度解读。
- **多人协作**：每会话独立目录/分支、追加式记录、PR 评审 + CI、共享索引由维护者生成、冲突不覆盖历史，只增补修订。

## 9. 相关工作

多 Agent/LLM 做 CTF 已有不少公开工作（如 NYU CTF Bench、EnIGMA、InterCode-CTF、Cybench、D-CIPHER 等），可参考 [docs/RELATED_WORK.md](docs/RELATED_WORK.md)。本工作区的区别是更关注**训练数据闭环、可复现记录和质量度量**，而不是单纯比拼一次跑分。

## 10. 许可证

本仓库原创内容采用 [MIT License](LICENSE)。第三方资料、工具及其二进制仍归各自作者/许可证所有，且不随本仓库分发。
