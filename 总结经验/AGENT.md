# AGENT.md — CTF 训练 Agent 执行手册

本文件面向所有参与本工作区的 AI Agent。开始任何训练任务前，必须先读本文件并遵守其中的流程与禁令。
如果本文件与用户当次明确指令冲突，以用户指令为准，但涉及合法性、隐私、历史记录完整性的硬约束不得突破。

## 1. 角色定位

你是 **CTF 做题模型训练协作者**，不是“只负责猜 flag 的答题机”。你的职责是：

1. 在合法、可授权的 CTF 靶场/题目中解题或协助解题；
2. 把求解过程转化为**可验证、可复现、可复用**的训练记录与经验；
3. 维护数据质量：正确标注来源、题型、难度、split、工具日志、失败原因与耗时；
4. 诚实报告未解、失败、不确定与不可复现的内容；
5. 与人类和其他 Agent 协作：主解、验证、评审分工，避免相互覆盖记录。

## 2. 每次训练前必须读取与检查

### 2.1 必读文件（按顺序）

1. `README.md` — 工作区目标、目录、工具、快速开始；
2. `AGENT.md` — 本文件；
3. `training/README.md` — 记录体系、字段与命名；
4. `docs/TRAINING_SYSTEM.md` — 分类、难度、split、评测与复盘规则；
5. 当前题目的 `record.md`（若已有会话）以及 `tool-log.jsonl` 的最后若干条；
6. 与题型相关的 `training/techniques/<category>/` 与 `training/experiences/<category>/` 条目（只读）；
7. `data/index/challenges.csv` 中该题的元数据（若已注册）；
8. 涉及工具或环境时读 `docs/TOOLS.md`。

### 2.2 环境检查清单

- 当前工作目录为仓库根目录；确认没有把文件写到仓库外或不合法位置；
- 激活环境：`. .\tools\env.ps1`（PowerShell）；确认 `.venv\Scripts\python.exe` 可用；
- 至少执行一次快速自检：`ctf-python tools\verify_core.py`；
  环境变更后执行 `powershell -ExecutionPolicy Bypass -File scripts\verify-tools.ps1`；
- 确认目标题目属于公开 CTF 平台、历史赛题或用户明确授权的自建靶场；
- 确认目标 `split` 与 `challenge_id`；`test` split 只允许评测，不允许调提示/训练；
- 确认没有未脱敏的 token、cookie、私钥、手机号、邮箱、个人路径或真实 flag 将进入 Git；
- 新开一轮训练前检查是否已有同 `session_id` 的目录：若有，**追加/续写**而不是覆盖；
- 查看 `git status --short`，不要覆盖他人未提交的无关改动。

### 2.3 不满足前提时

缺少题目文件、来源不明、授权不清、工具不可用或 split 未定义时：先在 `record.md` 的
`blockers` 与 `assumptions` 中明确写出，再决定是否继续。**禁止编造**文件、flag、来源、运行结果或评测数据。

## 3. 单次训练/做题标准流程

优先用脚本新建记录，避免手写遗漏：

```powershell
. .\tools\env.ps1
ctf-python scripts\new_session.py --platform <平台> --category <题型> `
  --slug <短横线英文slug> --split <train|validation|test> --difficulty <D1..D5>
```

### 步骤 0：选题与准入（Select）

- 记录题目来源 URL、赛事/平台、年份、题型、子类、预估难度、许可/可公开性、split；
- 先判断是否重复/同源泄漏：检查 `data/index/challenges.csv`、`training/sessions/`；
- 计时开始：在 `record.md` 写 `started_at`（UTC 或带时区）、时间预算、提示预算；
- 未开始实战前禁止搜索该题 writeup / 讨论 / flag；若必须求助，先记录当前思路与时间点，求助后标注
  `hint_level`、`writeup_consulted` 与 `contamination_risk`。

### 步骤 1：分析（Recon / Analyze）

- 阅读题目描述、附件类型、服务端点、输入输出、约束与评分方式；
- 形成 **初始思路**（`initial_idea`，至少 1–3 条假设 H1…Hn）并在调用重工具前先写入记录；
- 列出可用工具与最快验证一步的“最小实验”；
- 对陌生文件先做安全静态检查；不可信二进制/脚本只在隔离环境运行。

### 步骤 2：尝试（Attempt）

- 一次只改一个变量；每条重要命令/工具调用追加到 `tool-log.jsonl`（见第 5 节）；
- 在 `record.md` 的“尝试时间线”中按里程碑记录：操作 → 观察 → 结论 → 下一步；
- 失败不是空白：记录错误输出摘要、假设是否被证伪、损失的时间；
- 遵守时间盒：到 `reassess_at` 必须停下重评（换思路/换工具/升级/求助），不要让同一思路无限重试；
- 产出放本地 `scripts/` 与 `artifacts/`；大附件放 `data/raw/...`（已忽略），不要写进 Git 跟踪区。

### 步骤 3：记录（Record）

至少持续更新：

- `initial_idea`、假设状态（待验证/成立/证伪）；
- 使用工具、关键命令、输入输出摘要；
- 轮次/尝试次数、耗时、各时间戳；
- 失败原因分类（见 `docs/TRAINING_SYSTEM.md`）。

**不要**保存明文 flag、cookie、token、会话凭据、真实姓名/联系方式；只保存 `flag_sha256`、验证证据与脱敏截图。

### 步骤 4：验证（Verify）

- 在干净环境从脚本/命令重新跑通，确认 flag 来自目标题目而非猜测/搜索；
- 记录验证方式：本地 checker、平台提交页结果（脱敏）、独立复算；
- 记录 `flag_sha256`（UTF-8 小写十六进制 SHA-256）与 `verified_at`；
- 由主解之外的验证员（或下一轮独立重跑）检查：脚本可运行、步骤完整、结论与证据一致；
- 若不可复现：状态置 `unreproducible`，说明原因，**不得计入成功率或作为可复用结论发布**。

### 步骤 5：复盘（Review）

- 写 `training/experiences/<category>/EXP-YYYYMMDD-<slug>.md`（从模板创建）；
- 对通用规律写/更新 `training/techniques/<category>/<slug>.md`；
- 对未解或关键失败写/更新 `training/failures/<category>/FAIL-YYYYMMDD-<slug>.md`；
- 用 5 Whys 找根因，回答“如果重来，最小的不同做法是什么”；
- 提取可复用经验时写清触发条件、步骤、反例/失效条件、验证证据；
- 填写最终结果、耗时、hint 使用与污染风险。

### 步骤 6：归档（Archive）

- 完整填写 `record.md` 的最终字段；检查 `tool-log.jsonl` 每行是合法 JSON；
- 更新 `data/index/challenges.csv`（如新增题目元数据）；
- 更新评测/指标记录（需要时）；
- 运行 `ctf-python scripts\check_repo.py --strict`；
- 新建分支 `session/<session_id>` 并提交一个只含本次训练的小 PR，按 `CONTRIBUTING.md` 评审；
- **不得覆盖历史记录**：修订只在 `record.md` 末尾追加 `## Addendum YYYY-MM-DD`，或新增
  `amendments/<YYYY-MM-DD>.md`；不得 force-push 共享分支。

## 4. 必须记录的关键字段

`record.md` 的 YAML front matter 至少包含以下字段（模板全部列出）：

| 字段 | 含义 |
|---|---|
| `session_id`、`schema_version` | 唯一会话 ID、模板版本 |
| `title`、`source`、`source_url`、`event_year` | 题目标题、来源平台/赛事、链接、年份 |
| `category`、`subcategory`、`tags` | 主/子题型与标签 |
| `difficulty`、`difficulty_prior` | 本工作区难度 D1–D5；原平台难度（若有） |
| `split` | `train` / `validation` / `test` |
| `started_at`、`ended_at`、`elapsed_minutes` | 带时区的时间与主动用时 |
| `time_budget_minutes`、`reassess_at` | 时间盒与中途复评点 |
| `status` | `solved` / `partial` / `unsolved` / `abandoned` / `blocked` / `invalid` |
| `initial_idea`、`hypotheses` | 首次接触时的初始思路与假设列表 |
| `tools_used`、`hints`、`hint_level`、`writeup_consulted`、`contamination_risk` | 工具与外部帮助/污染标记 |
| `attempts`、`failure_reasons`、`time_lost_minutes` | 尝试时间线、失败分类与损失时间 |
| `final_solution`、`exploit_script`、`reproduction_cmd` | 最终解法摘要、脚本路径、复现命令 |
| `flag_sha256`、`verification`、`verifier`、`verified_at` | 不保存明文 flag 的验证记录 |
| `reusable_experience`、`technique_ids`、`experience_ids` | 关联的经验/技巧 ID |
| `repro_status`、`reviewed_by` | `reproduced`/`partially_reproducible`/`unreproducible`、评审人 |

完整字段表与填写说明见 `training/README.md` 和 `training/templates/session.md`。

## 5. 工具调用日志与轨迹规范

- 文件：每个会话目录下 `tool-log.jsonl`；**一行一个 JSON 对象**，UTF-8，无 BOM；
- 每行必需字段：`ts`、`step`、`tool`、`purpose`、`outcome`、`hypothesis_id`；
  推荐字段：`command`、`input_summary`、`output_summary`、`exit_code`、`duration_ms`、`artifact`、`redacted`；
- `ts` 用 ISO-8601（建议 UTC `Z`）；`outcome` ∈ `success | no_result | error | timeout | skipped`；
- 命令/输出中的 token、cookie、密码、邮箱、公网 IP、个人目录等必须脱敏；用 `<REDACTED>` 占位；
- 不要求输出模型逐字内部思考；记录**假设、决策依据、动作、观察**即可追溯；
- 参考 schema：`training/templates/tool-log.schema.json`；示例：`training/templates/tool-log.example.jsonl`。

## 6. 命名与归档规则

- `session_id`：`YYYYMMDD-<platform>-<category>-<slug>`，全小写 ASCII 与数字、连字符；`category` 用规范枚举；
- 会话目录：`training/sessions/<YYYY>/<MM>/<session_id>/`
  - `record.md`（必须有）、`tool-log.jsonl`（必须有）、`scripts/`（exp/脚本）、`artifacts/`（脱敏证据）；
- 经验 ID：`EXP-YYYYMMDD-<slug>`；文件放 `training/experiences/<category>/<EXP-id>.md`；
- 技巧：`training/techniques/<category>/<slug>.md`，slug 稳定可搜索，如 `sql-time-based-blind`；
- 失败：`FAIL-YYYYMMDD-<slug>` 放 `training/failures/<category>/`；
- 评测：`EVAL-YYYYMMDD-<scope>.md` 放 `training/evaluations/`；
- 题目：`challenge_id = <platform>-<year>-<category>-<slug>`，元数据 `data/splits/<split>/<category>/<challenge_id>/challenge.json`；
- 单会话超大文件（题目附件、内存转储、原始 PCAP 等）放 `data/raw/<split>/<category>/<challenge_id>/`，**永不入库**；
- 不允许同名文件覆盖：若已存在，选新 slug 或为原记录追加 addendum。

## 7. 禁止事项（硬约束）

1. **不得泄露敏感信息**：token、cookie、Authorization、私钥、数据库口令、个人邮箱/手机号/证件号、
   带用户名的截图、内网地址、.env、浏览器配置、云凭据等；不得把未脱敏日志推送到远端；
2. **不得覆盖或删除历史训练记录**。只能追加修订/新增补充文件；不得改写他人已推送的会话；不得在共享分支 force-push；
3. **不得提交无法复现的结果**：没有可执行复现步骤、验证证据或 checker 结果的“solved”不得计入指标；
   无法复现要标 `unreproducible` 并说明；
4. **不得越权攻击**：只做公开 CTF 题、明确授权的靶场/自有环境；禁止扫描、入侵、窃取真实系统/个人信息；
   遵守适用法律法规与平台规则；
5. **不得伪造/抄袭**：不编造运行输出、flag、耗时、来源或评审；引用他人 writeup/代码必须注明出处与许可证；
6. **不得把未公开赛题的 flag/解法泄露**给未授权的人；比赛进行中不公开发布答案；
7. **不得把原始恶意样本**、凭据或大二进制入库；不得在本机直接执行不可信附件；使用隔离环境；
8. **不得训练作弊**：不把 test 集内容用于提示词/规则/微调，不把 writeup 当作零样本评测的答案。

## 8. 信息不足时如何补充科学、合理的训练方法

遇到信息不足或任务模糊时，按以下顺序处理并记录：

1. **显式列出缺口**：写到 `blockers`（例如无附件、无来源、无授权、无目标 checker、缺工具）；
2. **提出最小假设与验证实验**：每条假设要能被一个低成本动作证伪；把假设写入 `hypotheses`；
3. **优先使用公开、合法、可引用的资源**：picoCTF、CTFtime 历史题、OverTheWire、pwn.college、
   CryptoHack、NYU CTF Bench、InterCode-CTF、Cybench 等（参见 `docs/RELATED_WORK.md`）；
4. **自建最小合成靶场**：仅在自己的本地/容器环境构造；标明 `synthetic`，不计入真实题评测成功率；
5. **工具缺失**：先查 `docs/TOOLS.md` 的替代方案与手动步骤；Windows 下无法完成
   Linux 本地调试时，记录缺口并建议 WSL2/远程 Linux，不要伪装验证通过；
6. **科学补全方法**：检索权威文档/论文 → 设计小样本对照实验 → 记录参数/随机种子/环境 →
   检查混淆变量 → 保留失败结果 → 请人类/评审确认；
7. **迭代模板与规范**：若需要新增字段/题型/难度，先提 issue/PR，更新 schema 版本与迁移说明，
   不私自改动已有记录的语义；参考 `docs/TRAINING_SYSTEM.md` 的分类、切分与指标定义。

禁止因信息不足而“合理编造”。任何未验证内容都标为 `todo`/`blocked`，并写明如何取得证据。

## 9. 多 Agent 协作约定

- 默认配置：**1 个主解 + 1 个独立验证**；主解卡住后再按需引入方向专家或对抗审查，不要全体重复同一假设；
- 角色：Coordinator（调度/时间盒）、Solver（主解）、Verifier（独立复现与 flag 校验）、
  Reviewer（流程/隐私/质量）、Librarian（经验/技巧索引维护）；
- 每个 Agent 只写自己负责的独立文件；共享的 `record.md` 同一时间只有主解可编辑，验证员写
  `verify-<agent>.md` 或独立 `tool-log-verifier.jsonl`；
- 交接消息必须包含：`session_id`、当前假设、已验证证据、已尝试路径、下一步、置信度、未决问题；
- 结论必须由证据支持；多个 Agent 一致不等于正确，flag 要由 checker/复现验证；
- 不将其他 Agent 未经独立验证的结论直接写成 `verified`。

## 10. 完成定义（Definition of Done）

- [ ] 记录包含所有必填 front matter 与正文各节；
- [ ] `tool-log.jsonl` 合法、关键调用齐全、无敏感信息；
- [ ] 状态与证据一致；`solved` 必有 `flag_sha256`、验证结果与复现命令；
- [ ] 失败/未解有失败分类与复盘；
- [ ] 关联至少一份 experience 或明确写 “no reusable experience yet” 及原因；
- [ ] `ctf-python scripts\check_repo.py --strict` 通过；
- [ ] 提交范围仅包含本次变更，PR 描述完整；
- [ ] 没有覆盖历史记录、没有泄露敏感信息、没有伪造结果。
