# 训练会话归档

按 `YYYY/MM/<session_id>/` 存放真实训练会话；`session_id` 规范见 `project-docs/training-README.md`。

- 用 `ctf-python tooling\scripts\new_session.py ...` 生成，不要手工拼目录；
- 每个会话必须含 `record.md`、`tool-log.jsonl`，以及 `scripts/`、`artifacts/`；
- 创建后只追加内容；更正写在 `record.md` 的 `## Addendum` 或在同目录新增 `amendments/YYYY-MM-DD-*.md`；
- 禁止覆盖/删除历史会话；禁止提交原始 flag、凭据、大二进制或未脱敏数据；
- 状态为 `solved` 的记录必须有 `flag_sha256`、验证方法/人或 checker 结果与可复现命令；
- 新提交用分支 `session/<session_id>` 并更新 `memory/data/index/challenges.csv`（如新增题目元数据）；
- 提交前运行 `ctf-python tooling\scripts\check_repo.py --strict`。
