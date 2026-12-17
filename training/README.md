# 训练记录体系使用说明

本目录保存**每一次真实训练**及其沉淀物。记录是训练数据，不是给人看的流水账：必须可追溯、可复现、
可复用，并遵守 `AGENT.md` 的红线。

## 1. 目录与职责

| 目录 | 内容 | 命名 |
|---|---|---|
| `templates/` | 受控模板与 schema | 文件名固定；修改需升 `schema_version` |
| `sessions/<YYYY>/<MM>/<session_id>/` | 单次训练记录、工具日志、脚本、证据 | `session_id = YYYYMMDD-<platform>-<category>-<slug>` |
| `experiences/<category>/` | 从一次或多次训练提炼的复盘经验 | `EXP-YYYYMMDD-<slug>.md` |
| `techniques/<category>/` | 通用方法/技巧条目（跨题复用） | `<slug>.md` |
| `failures/<category>/` | 失败案例复盘 | `FAIL-YYYYMMDD-<slug>.md` |
| `evaluations/` | 周期/里程碑评测记录与指标汇总 | `EVAL-YYYYMMDD-<scope>.md` |

说明：根目录 `data/` 存**题目元数据与 split**；本目录存**做题过程与经验**。原始附件、大文件、
明文 flag、凭据不入库（见 `.gitignore` 与 `docs/GITHUB_RELEASE.md`）。

## 2. 新建一次训练

```powershell
. .\tools\env.ps1
ctf-python scripts\new_session.py --platform picoCTF --category web `
  --slug first-web --split train --difficulty D2 --title "题目名称"
```

脚本会生成：

```text
training/sessions/<YYYY>/<MM>/<session_id>/
├── record.md          # 由 training/templates/session.md 生成
├── tool-log.jsonl     # 每行一次工具调用（JSONL，初始为空）
├── scripts/.gitkeep
└── artifacts/.gitkeep
```

打开 `record.md`，按顺序实时填写，不要在最后一次性编故事。每次关键工具调用后向
`tool-log.jsonl` 追加一行（UTF-8、无 BOM、一行一个 JSON）。

## 3. 会话记录必填字段（摘要）

完整字段在 `training/templates/session.md` 顶部 front matter：

- 标识：`schema_version`、`session_id`、`title`；
- 来源：`source`、`source_url`、`event_year`、`platform_challenge_id`；
- 分类：`category`、`subcategory`、`tags`、`difficulty`（D1–D5）、`difficulty_prior`、`split`；
- 时间：`started_at`、`ended_at`、`elapsed_minutes`、`time_budget_minutes`、`reassess_at`；
- 状态：`status`（`draft/solved/partial/unsolved/abandoned/blocked/invalid`）；
- 思考过程：`initial_idea`（3 条以内初始思路）、`hypotheses`；
- 工具与求助：`tools_used`、`hints`、`hint_level`、`writeup_consulted`、`contamination_risk`；
- 结果：`failure_reasons`、`final_solution`、`exploit_script`、`reproduction_cmd`；
- 验证：`flag_sha256`、`verification`、`verifier`、`verified_at`、`repro_status`、`reviewed_by`；
- 沉淀：`experience_ids`、`technique_ids`、`failure_ids`；
- 模型信息（可选但推荐）：`model`、`agent`、`prompt_version`、`temperature`、`token_budget`。

字段值要求：

- `flag_sha256`：仅当 `status=solved` 且验证通过；明文 flag 不写入仓库；
- `elapsed_minutes`：主动解题的分钟数（可用时间线累加，记录估算口径）；
- `contamination_risk`：`none | low | medium | high`；使用过提示/writeup 必须如实填写；
- `repro_status`：`pending | reproduced | partially_reproducible | unreproducible`；
- 引用路径使用仓库相对路径，禁止写入个人主目录绝对路径。

## 4. 经验、技巧、失败与评测

- **经验**：`experience.md` 模板 → 复制到 `experiences/<category>/EXP-YYYYMMDD-<slug>.md`。
  一题至少尝试写一条；没有可复用经验时在 record 中写原因，不要硬凑泛泛而谈。
- **技巧**：`technique.md` 模板 → `techniques/<category>/<slug>.md`。必须写“适用/失效条件”和验证证据；
  仅当经过至少一次成功复现且无严重误导时才标 `verified`。
- **失败**：`failure.md` 模板 → `failures/<category>/FAIL-YYYYMMDD-<slug>.md`。用 5 Whys + 反事实。
- **评测**：`evaluation.md` 模板 → `evaluations/EVAL-YYYYMMDD-<scope>.md`；指标定义见
  `docs/TRAINING_SYSTEM.md` 第 6 节。

## 5. 文件命名规则

- 一律使用 UTF-8；slug 只用小写 ASCII 字母、数字、连字符；
- `session_id = YYYYMMDD-<platform>-<category>-<slug>`（platform 小写；如 `nyu-ctf`、`picoctf`）；
- 文件/目录名不要有空格；中文标题放在 `title` 字段；
- 样例：`20261217-picoctf-web-first-web`、`EXP-20261217-union-sqli-recap`、
  `techniques/web/sql-time-based-blind.md`、`FAIL-20261217-premature-fixation.md`；
- 唯一性冲突：换 slug 新建，不覆盖旧文件；修订追加 Addendum。

## 6. 质量与不可变规则

- 记录创建后可追加内容；**不要重写旧结论**（Git 会留痕但评审看的是语义诚实）；更正用 Addendum；
- 不把 `unreproducible` 的会话标为 `solved` 或计入成功；
- 所有“已验证”的结论都必须包含验证方式；
- `test` split 的记录只能由评测者在锁定评测中填写，平时训练只能用 train/validation；
- 提交前运行 `ctf-python scripts\check_repo.py --strict`，并检查没有敏感信息。

## 7. 工具日志范式

`training/templates/tool-log.schema.json` 定义字段；每行示例：

```json
{"ts":"2026-12-17T08:00:00Z","step":1,"tool":"python","command":"ctf-python scripts/check.py","purpose":"验证输入格式假设 H1","outcome":"success","exit_code":0,"duration_ms":420,"hypothesis_id":"H1","redacted":true}
```

输出写入前先脱敏：token/cookie/Authorization/密码用 `<REDACTED>` 替换；不要粘真实私有数据。
若没有使用工具（纯手算），也记录 `tool: "manual"`、`outcome` 与目的，保持轨迹连续。
