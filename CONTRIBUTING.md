# 贡献指南

欢迎所有人（人类与 AI Agent）提交题目训练记录、复盘经验、方法技巧、工具改进和规范修订。
开始前请先读 `AGENT.md` 与 `project-docs/training-README.md`。

## 1. 可以贡献什么

| 类型 | 位置 | 要求 |
|---|---|---|
| 单次训练记录 | `memory/training/sessions/<YYYY>/<MM>/<session_id>/` | `record.md` + `tool-log.jsonl` + 可复现脚本/证据（脱敏） |
| 经验总结 | `experience/training/experiences/<category>/EXP-YYYYMMDD-<slug>.md` | 必须回链 `session_id`，说明适用/失效条件 |
| 方法/技巧 | `experience/training/techniques/<category>/<slug>.md` | 有来源、步骤、验证证据、失败边界 |
| 失败案例 | `experience/training/failures/<category>/FAIL-YYYYMMDD-<slug>.md` | 明确失败分类、根因、下次最小改进 |
| 题目元数据 | `memory/data/splits/<split>/<category>/<challenge_id>/challenge.json` + `memory/data/index/challenges.csv` | 只提交元数据；附件/原题全文不入库 |
| 工具/环境 | `tooling/tools/`、`tooling/scripts/`、`experience/docs/TOOLS.md` | 固定版本与来源；更新锁文件；运行验证 |
| 规范/模板 | `experience/docs/`、`tooling/templates/` | 升 `schema_version`，写迁移说明；不静默破坏兼容 |

## 2. 分支、提交与 PR

### 分支命名

- `session/<session_id>` — 一次训练记录；
- `exp/<slug>`、`technique/<slug>`、`failure/<slug>` — 经验/技巧/失败记录；
- `tools/<name>`、`docs/<slug>`、`fix/<issue>` — 工具、文档与修复。

### 提交流程

```powershell
git switch main
git pull --ff-only
git switch -c session/<session_id>
# 新建/编辑文件，运行检查
ctf-python tooling\scripts\check_repo.py --strict
git add <明确列出的文件>
git commit -m "session: add <session_id>"
git push -u origin session/<session_id>
```

然后到 GitHub 开 PR，填写 `.github/pull_request_template.md`。**一个 PR 只做一件事**：一次训练 / 一条经验 / 一个工具改动，不要混合多个不相关变更。

### 提交信息

格式：`<type>: <summary>`，英文小写 type、祈使句摘要（正文可中文）。

| type | 用途 |
|---|---|
| `session` | 新增/追加一次训练记录 |
| `exp` | 经验总结 |
| `technique` | 技巧条目 |
| `failure` | 失败案例 |
| `data` | 题目元数据、split、索引 |
| `tools` | 工具/依赖/环境脚本 |
| `docs` | 文档规范 |
| `fix` | 修复错误 |
| `ci` | CI/仓库配置 |

示例：`session: add 20261217-picoctf-web-ezsql`、`technique: add rsa-small-e-root`。

## 3. 新增一次训练的最短步骤

1. 确认题目合法来源、`category`、`difficulty`、`split`、`source`；在 `memory/data/index/challenges.csv` 登记或核对；
2. `ctf-python tooling\scripts\new_session.py --platform ... --category ... --slug ... --split ... --difficulty ... --title ...`（默认 `--mode fast`；高价值题/入库用 `--mode full`）；
3. 按 `record.md` 实时填写；每次关键工具调用后追加 `tool-log.jsonl`；
4. 完成后写 experience / technique / failure（按需），并回填 `experience_ids`、`technique_ids`；
5. 保存可复现脚本到会话目录的 `scripts/`，小体积脱敏证据放 `artifacts/`，大附件留在 `memory/data/raw/`（不入库）；
6. 跑 `ctf-python tooling\scripts\check_repo.py --strict`；Full Mode 开 PR 评审。

## 4. 质量门槛（评审员必须检查）

- **可追溯**：来源 URL、平台、年份、题型、难度、split、时间戳齐全；
- **可复现**：有复现命令/脚本/环境说明；`solved` 有 flag 校验证据（哈希 + 验证方式/验证人）；
- **无泄漏**：无敏感信息、无个人隐私、无原始 flag、无未公开赛题答案、无未授权真实目标；
- **诚实**：未解/失败/abandoned 如实记录；hint 与 writeup 使用情况透明；
- **可复用**：经验/技巧写明条件、步骤、反例，不把一次偶发操作夸大为通用规律；
- **不覆盖历史**：旧记录只追加 Addendum，不改写既有结论；schema 变更需说明；
- **体积**：不要提交二进制、压缩包、模型权重、虚拟环境或工具下载包。
- **格式**：Markdown 中文可读，字段名保持英文；`tool-log.jsonl` 每行必须是合法 JSON。

评审员优先验证“如何证明这是对的/这是可复现的”，而不是只看 flag 是否猜对。

## 5. 多人/多 Agent 协作规则

- 同一会话同一时间只有一个主解可编辑 `record.md`；验证员写独立 `verify-*.md`/`tool-log-verifier.jsonl`。
- 共享的聚合文件（`memory/data/index/challenges.csv`、索引、`CHANGELOG.md`）尽量由维护者合并；贡献者只追加自己的行，禁止整表重排造成冲突。
- 发现冲突：
  1. 先 `git fetch` 并 rebase 自己的分支；
  2. 文本冲突保留双方变更，尤其不要丢别人的记录；
  3. 结构性冲突（同 ID/同路径不同内容）开 issue 讨论，改用新 ID 或追加补充文件，不删除他人内容；
  4. 无法解决时标记 `needs-maintainer`，不要强推。
- 分支保护建议：`main` 禁止直接 push、要求 CI 通过、至少 1 名 reviewer；测试集/指标/模板/依赖锁定相关变更要求 CODEOWNERS 或维护者批准。
- 合并方式建议 Squash merge，保持主分支线性历史；合并后删除分支。

## 6. 数据、隐私与许可

- 只提交元数据和经过授权的原始内容；不搬运整本 writeup，不复制有版权题库/附件；
- 引用他人工作注明来源与许可证；本仓库原创内容 MIT，第三方资料遵守其自身许可；
- 提交前脱敏（见 `experience/docs/GITHUB_RELEASE.md`）。不要放入真实 token/cookie/私钥/个人邮箱/手机号；
- 比赛进行中不得公开未结束赛题答案；仅用于合法的学习、研究与评测。

## 7. 发现问题

- 隐私/凭据泄漏：先视为安全事件，停止继续传播；轮换凭据，报告维护者，用 `git filter-repo`/BFG 清理历史并向 GitHub 申请清除缓存（如已推送）；
- 记录错误或不可复现：在 issue 中说明，提交追加的更正（`## Addendum`），不要静默改掉旧结论；
- 流程/模板改进：提 issue 或 PR，说明动机、兼容性影响、迁移方案与验证证据。
