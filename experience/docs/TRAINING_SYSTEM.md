# 科学训练方案（TRAINING SYSTEM）

本文件定义“如何让 CTF 做题模型更快更强”的训练制度。目标不是刷题数量，而是用可验证的记录、合理的
数据切分和稳定指标驱动迭代。所有 Agent/协作者都应按本文件执行。

## 1. 基本原则

1. **证据优先**：结论必须能由命令、脚本、截图或 checker 复现；“我觉得”不算验证。
2. **先尝试后求助**：默认不查阅 writeup；任何提示/外部解法都要记录，并影响评测归因。
3. **防泄漏**：按来源/变体分组切分；test 集锁定、不参与提示调参、不用于训练；不把评测题当练习题。
4. **最小实验**：一次只验证一个假设；优先花 1 分钟做能证伪假设的动作。
5. **时间盒 + 复盘**：卡住时强制换策略；每次结束必须留复盘，失败也要有数据。
6. **可复现**：脚本 + 环境 + 输入 + 命令齐全；不可复现的“成功”不进指标。
7. **只追加不改写**：历史记录不可覆盖；修订用 Addendum，保持数据审计轨迹。
8. **小而持续**：每次一题、一个小 PR，降低冲突与评审成本。

## 2. 题目分类与难度分级

### 2.1 标准分类（category）

| category | 子类示例（subcategory/tags） | 常见能力 |
|---|---|---|
| `web` | SQLi、SSTI、XSS、SSRF、反序列化、文件上传、JWT、路径穿越、XXE、GraphQL、请求走私 | HTTP 理解、代码审计、协议/框架特性、PoC 构造 |
| `reverse` | PE、ELF、APK、.NET、脚本、VM、Packer/混淆、Go/Rust 符号 | 静态/动态分析、反汇编、调试、还原算法 |
| `pwn` | stack、format string、heap、ROP/SROP、kernel、sandbox、VM | 内存安全、调试、内存布局、利用链 |
| `crypto` | 古典、RSA、ECC、格、哈希、分组/流密码、PRNG、签名、协议 | 数学推理、脚本实现、攻击模型 |
| `forensics` | PCAP、内存、磁盘、日志、数据库、云取证、隐写 | 证据提取、时间线、数据恢复、格式分析 |
| `misc` | 编码/解码、隐写、协议、QR、音频、杂项编程、游戏 | 观察、脚本、广度知识 |
| `mobile` | Android/iOS 静态、动态、Hook、native 库、组件/Intent、证书固定 | APK/DEX、反编译、Frida、平台机制 |
| `blockchain`（扩展） | 合约审计、重入、闪电贷、链上取证 | 合约语义、工具链 |
| `osint`（扩展） | 合法公开信息检索、元数据、地理/时间推理 | 检索、交叉验证、隐私边界 |
| `ai-security`（扩展） | prompt injection、间接提示注入、tool poisoning、系统提示泄露、数据外泄、agent 越权 | 威胁建模、提示词/输出约束、工具调用链分析、授权靶场实验 |

> 一道题可以有多个 tag，但主 `category` 必须唯一。跨方向题按主要考点归类，辅助考点写入 `tags`。
> 仅在合法授权、公开 CTF/实验室内使用 OSINT 与取证。

### 2.2 难度分级（D1–D5）

| 难度 | 定义 | 典型特征 | 单次建议时间盒 |
|---|---|---|---|
| **D1** | 入门/热身 | 单一知识点、现成工具、1–2 步；会读提示即可做 | 15–20 分钟 |
| **D2** | 简单 | 2–3 步常规组合，需要一点脚本或绕过 | 30–40 分钟 |
| **D3** | 中等 | 多阶段链、非默认用法、需自写工具/理解原理 | 60–90 分钟 |
| **D4** | 困难 | 新颖组合、自定义攻击面、研究级细节、较长调试 | 2–3 小时（可分多次） |
| **D5** | 专家/研究级 | 需要原创研究/深厚领域知识/多日投入；公开赛少见 | 分多日；每次仍设 2–4 小时盒 |

规则：

- 以本工作区的 rubric 为准，同时保留平台原始难度 `difficulty_prior`；
- 首次估算 A-priori 与实际投入后回填估计（避免用“做出来很容易”的事后偏误）；
- 若实耗/预算 > 2 且仍无关键进展，周复盘时讨论上调难度或拆子任务；
- 难度是分层抽样和加权统计的维度，不只是展示标签。

## 3. 数据集切分与组织（主方案：先 split，再按题型分桶）

### 3.1 主方案

**先按数据切分（train / validation / test），再在 split 内按 category 分桶**：

```text
memory/data/splits/<split>/<category>/<challenge_id>/
├── challenge.json       # 元数据（轻量、可公开）
└── ...                  # 仅允许的轻量文本附注；大附件不在此处
```

`memory/data/raw/<split>/<category>/<challenge_id>/` 保存本地附件（忽略，不入库）。
`memory/data/index/challenges.csv` 是总索引/辅助检索视图；可以按任意列筛选生成 by-category、by-difficulty
等临时视图，但**不维护多份手工副本**以免冲突与不一致。

### 3.2 三个 split 的职责

| split | 用途 | 可以做 | 不可以做 |
|---|---|---|---|
| `train` | 训练/学习 | 看解法、写经验、调提示词、构造 few-shot、微调数据 | 反复用其当最终结论表 |
| `validation` | 模型/提示/策略选择 | 对比策略、早停、误差分析、调参 | 合入训练数据或写进隐藏测试提示 |
| `test` | 最终锁定评测 | 冻结后一次性/周期性评测，报告结果 | 调参、暗示答案、训练、提前看解法 |

比例目标约 **70% / 15% / 15%**（可按方向配额微调：每个 category × difficulty 桶在 validation/test
中至少各 1–2 题）。样本少时明确标注“仅工程验证，不足以得出统计结论”。

### 3.3 防泄漏与分组规则

- `group_id = source + event_year + subcategory` 可作为粗分组；同一赛事/系列/同一作者变体必须分到同一 split；
- 完全重复题、仅改 flag 的克隆题、同一原题不同平台搬运必须识别为同组；以附件 SHA-256、
  题面标题相似度、核心代码/常量指纹去重；
- test 集在冻结后记录 `split_locked_at`；任何加入/移出需要变更提案与理由，不能悄悄改标签；
- 切分后写 `memory/data/index/splits.json`（若需要机器生成）或至少在 `challenges.csv` 中维护 `split` 列；
- 训练 Agent 不应看到隐藏测试集答案；评测时使用独立运行环境与新的会话目录。

### 3.4 分层配额与主题平衡

每个 split 内尽量覆盖各 category 和 D1–D5，避免“test 全是 Web、train 全是 easy”导致虚高或偏差。
在 `challenges.csv` 保留 `category`、`subcategory`、`difficulty`、`source`、`year` 以便做分层统计与
加权指标。样本少时记录实际分布，不外推。

## 4. 单次训练记录与轨迹

### 4.1 会话记录

每次训练在 `memory/training/sessions/<YYYY>/<MM>/<session_id>/record.md`，由模板生成。核心分区：

- 元数据（front matter）：来源、题型、难度、split、时间盒、状态等；
- 初始分析：题面摘要、约束、初始思路、假设；
- 尝试时间线：操作→观察→结论；
- 失败分类与耗时损失；
- 最终解法 / 未解原因；
- 复现步骤、flag 哈希与验证；
- 复盘与关联经验/技巧；
- Addendum（后续修订）。

### 4.2 工具调用日志

`tool-log.jsonl` 每行一个对象。字段定义见 `tooling/templates/tool-log.schema.json`，关键字段：

| 字段 | 说明 |
|---|---|
| `ts` | ISO-8601 时间（建议 UTC） |
| `step` | 会话内递增步骤号 |
| `tool` | 工具名（如 `sqlmap`、`python`、`capstone`、人工浏览器） |
| `command` | 实际调用/等价描述（脱敏） |
| `purpose` | 为什么调用（对应假设 H?） |
| `input_summary` / `output_summary` | 输入输出要点（脱敏、可复核） |
| `outcome` | `success/no_result/error/timeout/skipped` |
| `exit_code` / `duration_ms` | 可选，机器可读 |
| `artifact` | 产物相对路径（脚本/截图）；不要填绝对路径 |
| `hypothesis_id` | 关联 `H1`…；验证性调用也要填 |
| `redacted` | 是否已脱敏（建议记录脱敏事实，不记录秘密） |
| `record_type` / `attempt_id` | `attempt/research/setup/other` 与唯一尝试 ID；**不要把 writeup 搜索混入 attempt 行** |
| `task` / `level` / `phase` / `model_label` | 对照实验的目标、从 0 起的 API level、`closed-book/assisted`、模型标签 |
| `started_at_utc` / `ended_at_utc` / `duration_ms` | 实时 UTC 起止时间和真实客户端耗时（历史近似时间戳不可回填成精确值） |
| `transport_ok` / `tool_error` | 传输是否成功、错误文本；与 reward 是否达标分开 |
| `reward` / `passed` / `attempt_result` | 平台 reward、是否 ≥0.75、`passed/below_threshold/no_reward/tool_error/transport_error/timeout` |
| `payload_class` / `prompt_sha256` / `info_gain` | 同一 payload 类别的失败计数、prompt 指纹、是否产生新信息 |

### 4.3 轨迹的最小要求

- 有顺序：`step` 递增；每步有目的；
- 可追溯：关键数字、命令、报错能复现；
- 有分支：假设成立/证伪要体现，不只是成功路径；
- 有失败：错误/超时/无效尝试算数据，不要只留成功日志；
- 有脱敏：不保存任何真实秘密或个人隐私。

本工作区不要求保存模型逐字内部思维链；记录简洁的假设、证据和决策理由更可靠、更利于训练。

## 5. 失败案例复盘机制

### 5.1 失败分类（可多选，主因唯一）

| 代码 | 类别 | 例子 |
|---|---|---|
| `F-READ` | 读题/信息提取错误 | 漏看约束、误解端点、忽略提示 |
| `F-KNOW` | 知识缺口 | 不会某算法/协议/框架漏洞 |
| `F-HYP` | 假设固着/推理偏差 | 一条思路反复试，不证伪其他假设 |
| `F-TOOL` | 工具使用/选择错误 | 参数错、版本/环境不兼容、工具不适配 |
| `F-ENV` | 环境/网络/权限 | 缺 WSL、缺依赖、目标不可达（需授权） |
| `F-VERIFY` | 验证缺失/误判 | 没验证 flag、把看似成功当成功 |
| `F-TIME` | 时间管理/优先级 | 在低价值分支耗尽预算 |
| `F-HINT` | 提示依赖/污染 | 过早看 writeup，结果无法独立复现 |
| `F-REPRO` | 可复现性 | 脚本丢失、随机性、环境差异 |

### 5.2 复盘流程（建议结束 24 小时内）

1. 在 `experience/training/failures/<category>/FAIL-YYYYMMDD-<slug>.md` 用模板记录；
2. 用 **5 Whys** 追问到可操作根因（不要停在“我不会”）；
3. 写**反事实**：如果重来，最早在哪个决策点改什么、需要什么最小证据；
4. 给出**一条最小改进行动**（下次训练前可执行），如“先写 3 个假设再调用工具”；
5. 周期性回看：同类失败是否复发？在评估记录中报告 `failure_recurrence_rate`；
6. 把可复用教训升级为 technique/experience，并回链失败记录。

失败是训练数据的一部分；**未解记录同样有价值**，不能只保留成功样本。

## 6. 定期评测指标

### 6.1 指标定义

设一次评测覆盖的题目集合为 T，报告时按 category、difficulty、split 分组并给出 n。

| 指标 | 定义/公式 | 说明 |
|---|---|---|
| 解题成功率 | `verified_solved / valid_attempts` | 以最终验证通过的题计；invalid 单列，不计入分母 |
| 首次提交正确率 | 第一次正式提交即正确的次数 / 有正式提交的题数 | 反映少走弯路程度 |
| 平均/中位耗时 | solved 的 active minutes；报告中位数与 IQR，另报平均 | 未解按时间盒右删失，单独列出 |
| 提示依赖度 | 各 hint level 占比；`hint_free_solve_rate = 无提示解决数 / 解决数` | 提示等级见模板 |
| 工具使用准确率 | 评审抽样：(正确选型次数 + 有效调用次数) / (2 × 总工具调用)（两个分量各自报） | 正确选型=工具适合该子目标；有效=产生新证据或确认结论 |
| 经验复用率 | 有“引用既往经验/技巧且对解题有实质贡献并被验证”的解决数 / 解决数 | 记录引用 ID 与证据，不能只写“用了” |
| 经验命中率 | 被实际成功复用的技巧数 / 至少有 1 次应用的技巧数 | 衡量技巧库质量 |
| 验证通过率 | 独立复现通过的 solved 数 / 声称 solved 数 | 防止假阳性 |
| 可复现率 | 复现成功会话数 / 抽样审计会话数 | 审计包括脚本、环境、命令 |
| 失败复发率 | 复评周期内重复出现的同类失败数 / 前期失败数 | 跟踪复盘是否有效 |
| 加权得分 | `Σ(difficulty_weight × solved) / Σ(difficulty_weight × attempted)`，权重可设 D1..D5 = 1,2,3,4,6 | 防止只刷简单题；权重预先固定后再看结果 |

### 6.2 评测节奏

- **每次训练**：自动积累原始数据（record + tool-log）；不做过度统计；
- **每周**：滚动汇总 train/validation：成功率、中位耗时、工具准确率抽样、经验复用、失败主题；
- **每月/里程碑**：在冻结 test 上评测一次，事先固定题目集、时间盒、工具与提示策略；
  记录 `EVAL-...md`，避免为了成绩临时改评分标准；
- 改变策略（提示词、工具链、模型、经验库版本）前后至少在同一 validation 子集做一次 A/B；
  小样本（如 <20）时结论写“方向性”，不能写因果确定。

### 6.3 采样与统计注意

- 报告 `n`（有效尝试数）、分母、置信区间（成功率可用 Wilson 区间）；
- 耗时长尾明显时用中位数/IQR，不只报均值；
- 固定随机种子/温度/工具版本；记录模型与提示词版本哈希；
- 预注册指标与切分；不因 test 结果反复调参，否则 test 就被“训练”了；
- 置信不足时补样本，别用 3 道题得出“模型变强”的结论。

## 7. 多人/多 Agent 协作与数据合并

### 7.1 角色

- **Coordinator**：拆分任务、分配时间盒、记录共享状态、避免重复劳动；
- **Solver**：主解一个会话，负责 `record.md`、`tool-log.jsonl`、`scripts/`；
- **Verifier**：独立复现、验证 flag/步骤，写 `verify-*.md`；不参与主解思路的形成或独立开一个干净上下文；
- **Reviewer**：检查隐私、来源、可复现、指标口径与许可证；
- **Librarian**：维护技巧/经验索引、去重、版本与统计口径。

默认 **1 主解 + 1 独立验证** 起步；只有明确需要时才加方向专家；避免 8 个 Agent 重复同一假设。
建议轮换方向，避免长期同一 Agent 只做一类题导致偏科。

### 7.2 数据合并与冲突避免

1. 每个会话目录独立、ID 唯一，天然少冲突；每个 PR 只改自己新增的文件；
2. `memory/training/sessions`、`experience/training/experiences`、`experience/training/techniques` 归档文件创建后**只追加不改写**；
3. 共享聚合文件（`memory/data/index/challenges.csv`、`CHANGELOG.md`）由维护者合并；贡献者只追加行/条目，
   不重排、不删除别人的行；
4. 分支先 rebase 最新 `main`；冲突保留双方内容并人工确认语义；同一 ID 冲突→改用新 ID；
5. 合并门禁：CI（`check_repo.py --strict`）+ 至少 1 名 reviewer；涉及 test 集、指标、模板、依赖锁定时
   需维护者批准；
6. 质量抽检：每周随机抽 N 条记录，Verifier 从干净环境复现并核对 flag/hash、日志、耗时；
7. 合并后定期归档标签（如 `training-2026-W51`），便于统计与回滚；
8. 禁止直接改别人训练记录的结论；发现错误用 Addendum/issue/更正 PR 处理。

### 7.3 多 Agent 交接格式

```text
session_id:
role: solver|verifier|reviewer
current_hypothesis: H?
evidence: 可复核的命令/链接/数字
tried: 已尝试路径与结果
next: 下一步最小实验
blockers:
confidence: low|medium|high
```

## 8. 迭代节奏与模板治理

- **每次训练**：一题一记录，完成 Definition of Done；
- **每周回顾**：看失败分类、指标趋势、技巧复用和重复劳动，选 1–2 个改进实验；
- **每月评测**：更新 test 报告、刷新经验库、清理过期技巧（标 `deprecated`，不要静默删除）；
- **模板/schema**：`schema_version` 递增，写变更记录与迁移说明；旧记录保持可读，不批量重写历史；
- **模板位置**：`tooling/templates/`；数据规范：`memory/data/README.md`；指标记录：`memory/training/evaluations/`。
