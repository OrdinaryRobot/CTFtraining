# GitHub 发布前检查与说明

> 目标：让仓库可以安全、合规地公开到 GitHub，方便更多人协作训练；同时避免把本地 3.5 GB 工具包、
> 凭据、真实 flag、个人隐私或版权内容推上去。

## 1. GitHub 平台硬约束与仓库策略

| 项目 | GitHub/工程约束 | 本仓库做法 |
|---|---|---|
| 单文件大小 | 硬上限 100 MB，>50 MB 警告 | 阻断 >20 MB，警告 >5 MB；建议全仓库 <50 MB |
| 仓库体积 | 应保持轻量，不应把二进制/依赖塞进 Git | `tooling/.venv`、`tooling/tools/local`、`tooling/tools/downloads`、原始资料/网安包、测试附件全部忽略 |
| 敏感信息 | 公开仓库不可撤回历史中的秘密 | 提交前扫描；误提交必须轮换凭据并清理 Git 历史 |
| 许可证 | 无许可证默认保留全部权利，不利于协作 | 原创内容 MIT；第三方内容不入库，遵守其原许可 |
| 社区规范 | 遵守 GitHub Terms / Acceptable Use / Community Guidelines；禁止恶意代码、骚扰、垃圾信息、隐私泄露 | 仅合法授权的 CTF/靶场；禁止真实攻击、凭据窃取、恶意样本 |
| 自动化 | CI 必须默认无秘密、最小权限 | `permissions: contents: read`，只用 Python 标准库检查，不运行不可信题目脚本 |

## 2. 当前发布状态

- [x] README、AGENT、CONTRIBUTING、LICENSE、CHANGELOG 存在；
- [x] 训练记录/经验/技巧/失败/评测模板与数据规范落地；
- [x] 工具清单、锁文件、下载哈希、验证结果与缺口文档化；
- [x] `.gitignore` 忽略本地重资产与敏感文件；
- [x] `tooling/scripts/check_repo.py --strict` 作为发布阻断器；
- [x] 已初始化本地 Git 仓库并做基线提交（如已执行；以 `git status` 为准）；
- [ ] 配置 GitHub 远端仓库与分支保护（由维护者完成，**尚未推送**）；
- [ ] 在 GitHub Actions 上确认 CI 通过（推送后由平台执行）。

### 明确阻断发布的情况（必须修复后才能 push）

出现以下任意一项，立即停止发布并在 issue/PR 中记录：

1. 有任何真实 token、Cookie、私钥、口令、`.env`、云凭据、个人邮箱/手机号/证件号、真实姓名或可识别个人的截图；
2. 有未公开赛题的 flag、答案、附件，或任何真实目标的未授权数据；
3. 有题目二进制/大压缩包/虚拟环境/工具安装包被 `git add`（即便随后删除，历史里仍在）；
4. 记录声称 `solved` 但缺少可复现步骤、验证证据或 `flag_sha256`；
5. 引用了无许可证/禁止再分发的 writeup、题面或附件；
6. `check_repo.py --strict` 报错未解决，或 CI 失败；
7. 已知工具未验证却写成“已验证”；未验证项未标注。

## 3. 提交前检查命令（可运行）

在仓库根目录、已激活环境后运行：

```powershell
. .\tooling\tools\env.ps1

# 1) 环境与工具自检（换机/升级后必须；平时可每周）
ctf-python tooling\tools\verify_core.py
powershell -ExecutionPolicy Bypass -File tooling\scripts\verify-tools.ps1

# 2) 仓库结构与敏感内容的强制门禁（必须通过）
ctf-python tooling\scripts\check_repo.py --strict

# 3) 查看将要发布什么
git status --short
git diff --stat
git diff --cached --stat
git ls-files | Measure-Object -Line
git ls-files | Select-String -Pattern '^(\.venv|tooling/tools/local|tooling/tools/downloads|memory/data/raw|memory/data/quarantine|tooling/网安|references/awesome-ctf|references/ctf-wiki-master|tooling/prompt-optimizer)/'
# 上一行应无输出；若有输出，说明本地资源被跟踪，必须移除并清理历史。

# 4) 检查忽略规则是否生效（示例）
git check-ignore -v .venv tooling\tools\local tooling\tools\downloads tooling\网安 references\awesome-ctf references\ctf-wiki-master tooling\prompt-optimizer memory\data\raw
```

`check_repo.py` 的规则（详见 `tooling/scripts/check_repo.py` 头部说明）：

- 必需路径/模板/文档存在；
- Git 跟踪文件中无被禁止的大目录；
- 文件大小 >20 MB 为错误、>5 MB 为警告；
- 扫描私钥、云/平台 token、疑似密码赋值、疑似明文 flag、中国手机号/身份证号、本机用户绝对路径；
- 检查冲突标记（`<<<<<<<`/`>>>>>>>`）与 JSONL 合法 JSON；
- 检查 `tooling/.venv`/`tooling/tools/local` 等未跟踪，但检查工作区待提交候选文件。

> CI 在 GitHub Actions 上使用 Python 标准库运行同一脚本（无第三方依赖），命令：
> `python3 tooling/scripts/check_repo.py --strict`（见 `.github/workflows/repo-check.yml`）。

## 4. 隐私 / 敏感信息清理清单

**提交前逐项确认（全部应为“无”）**：

- [ ] API key / access token / OAuth token / GitHub token / SSH key；
- [ ] `.env*`、`.npmrc`、`.pypirc`、`.netrc`、浏览器配置、Cookie/Authorization/HAR；
- [ ] 数据库口令、靶机真实口令、内网 IP/域名/资产清单、未授权扫描结果；
- [ ] 真实 flag 明文（应只留 `flag_sha256` 与验证方式）；比赛进行中的题解/flag；
- [ ] 个人姓名、邮箱、手机号、身份证号、住址、学号、工作单位、社交账号、聊天记录；
- [ ] 带本机用户名/主目录的路径（例如 Windows `C:\Users\<名字>`）、hostname、截图中的用户名/桌面文件；
- [ ] 他人隐私数据、未授权获取的数据库/日志/镜像/内存转储；
- [ ] 第三方受限材料（题库全文、付费 writeup、未开放许可的代码/附件）。

**脱敏做法**：

- 日志/命令把秘密替换为 `<REDACTED>` 后再写入 `tool-log.jsonl`；
- 截图裁剪/打码账号、主机名、路径、IP、token；不提交原始内存/PCAP/数据库；
- 题目附件放 `memory/data/raw/...`（已忽略）并在元数据中记录来源、许可、SHA-256；
- 不提交明文 flag；如需证明，用 `flag_sha256`（小写 hex SHA-256）与 checker/平台验证摘要；
- 使用 `git grep -n -I -E` 辅助人工复核（示例：搜索 `token`、`secret`、`flag` 等关键词并按上下文判断）。

**误提交后的处置**：

1. 不要继续推送或用新提交“删除”来掩盖；历史仍包含秘密；
2. 立刻吊销/轮换泄露的凭据（先于一切清理）；
3. 使用 `git filter-repo`（推荐）或 BFG 重写历史并强推（只在自己有权限的仓库，先通知协作者）；
4. 向 GitHub 申请清除缓存/隐藏敏感内容，按平台流程报告；
5. 在 issue/复盘记录中写清影响范围与修复。

## 5. 大文件与依赖审查

- 不提交：`tooling/.venv/`、`node_modules/`、`tooling/tools/local/`、`tooling/tools/downloads/`、`memory/data/raw/`、`memory/data/quarantine/`、`.private/`、
  旧资料与第三方目录（`references/awesome-ctf/`、`references/ctf-wiki-master/`、`tooling/prompt-optimizer/`、`tooling/网安/`）及常见二进制；
- 工具可复现：版本锁定在 `tooling/tools/requirements-lock.txt`；下载 URL + SHA-256 在 `tooling/tools/manifest.json` 与
  `experience/docs/TOOLS.md`；不使用未固定版本的 `latest`；
- 依赖合法性：只使用官方 PyPI/GitHub Release；记录版本与许可证；不提交破解/许可不明二进制；
- 本地旧工具（IDA/Burp 等）只是本机环境，不入库、不声明许可证；使用者自行确认合法授权。

## 6. 许可证与合规

- 本仓库原创内容（文档、模板、脚本、规范）采用 **MIT**，见 `LICENSE`；
- 引用他人工作：注明来源、作者、许可证；不能改写成自己的原创；
- CTF Wiki 等第三方资料使用 CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享），本仓库默认不复制其正文/附件；
- 若贡献者希望提交自己的 writeup/脚本，视为同意以 MIT 发布（除非另行声明兼容许可证）；
- 禁止把商业软件、付费题库、泄露数据、恶意样本作为贡献内容；
- 本项目不是法律意见；公开发布前建议维护者按所在组织/地区的法务要求复核。

## 7. 实际操作步骤（维护者）

```powershell
# 1. 确保当前分支与历史干净
git status --short
git log --oneline -5

# 2. 强制检查
. .\tooling\tools\env.ps1
ctf-python tooling\scripts\check_repo.py --strict

# 3. 建立 GitHub 仓库（空仓库）后添加远端；仓库名/组织由维护者确认
git remote add origin https://github.com/<your-org>/<your-repo>.git
git branch -M main
git push -u origin main
```

推送后在 GitHub 设置：

- 保护 `main`：Require PR、Require status checks（repo-check）、Require review、禁止 force-push、禁止删除；
- Secret scanning / push protection（公开仓库可用时开启）；
- 添加仓库描述与 topics（`ctf`、`training-data`、`agent`、`cybersecurity-education`），启用 Discussions/Issues；
- 检查 Settings → Actions → General 权限为最小（CI 只读）；
- 首次发布后手动确认 Actions 绿色、文件列表无本地大目录。

## 8. 合规红线

详见 `experience/docs/COMPLIANCE.md`。核心：只对公开 CTF/自建靶场/明确授权目标进行学习与研究；不进行未授权入侵、
扫描、渗透；不传播恶意代码、凭据、个人信息、违法工具；遵守中华人民共和国网络安全、数据安全、
个人信息保护等适用法律法规及 GitHub 规则。任何违反红线的 PR 一律拒绝，必要时移除内容并报告。
