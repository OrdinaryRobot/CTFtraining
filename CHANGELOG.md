# Changelog

本文件记录 **训练工作区本身**（模板、规范、工具环境）的版本变化，不记录做题过程。

格式参考 Keep a Changelog；版本号从 `0.1.0` 起步，模板 schema 变更需要在此注明并说明迁移方式。

## [Unreleased]

### Added
- 初始工作区：README、AGENT、贡献指南、合规与发布说明。
- 训练记录体系：session / experience / technique / failure / evaluation 模板。
- 数据体系：split-first 目录、challenge 元数据 schema、总索引 CSV。
- 工具环境与验证：Python venv、jadx、apktool、sqlmap、dirsearch、tshark、pwntools 等。
- 辅助脚本：`new_session.py`、`check_repo.py`、`verify-tools.ps1`、`bootstrap.ps1`。
- 流程与 AI 安全辅助：Fast/Full 执行模式与 `execution_mode` 字段；三振停手检查 `tooling/scripts/loop_guard.py`；`tooling/scripts/ai/` 的 payload 变体、多轮测试、输出判定与离线自测。
- 验证留档：`docs/verification/2026-12-17-tool-verification.md`；本地一键预检 `scripts/preflight.ps1` 与可选 `.githooks/pre-commit`。

### Changed
- 分类目录改为英文：`experience/`、`tooling/`、`memory/`、`project-docs/`、`references/`；同步适配 `.gitignore`、检查脚本、CI 与 Git hook 的路径。
- README 拆分为面向普通读者的仓库主页 `README.md` 与完整说明 `project-docs/README.md`；补充 AI 刷题训练网站清单与可确认的原工具/资料来源链接。
- `tooling/project-config/.gitignore` 保留分类整理前的原始忽略规则；根 `.gitignore` 为当前布局的适配版。
- `AGENT.md` 与贡献/训练说明的路径统一到当前 `experience/`、`tooling/`、`memory/`、`project-docs/` 布局；补充权限/来源边界、Fast/Full 模式和三次停手规则。
- `new_session.py` 默认 `--mode fast`；模板新增可选 `execution_mode`（旧记录缺该字段仍有效，按 Full 口径看待）。`tool-log` schema 新增可选 `payload_class`、`info_gain`。

### Fixed
- 修正目录重构后残留的旧路径：RWCTF 会话的 `exploit_script`/`reproduction_cmd` 与复现步骤、`TRAINING_SYSTEM.md`、`TOOLS.md`、`GITHUB_RELEASE.md`、验证报告命令、经验/技巧条目、`memory/` 与 `.github/` 模板中的 `scripts\`、`tools\`、`data/`、`training/` 旧前缀，以及 `文件分类整理报告.md` 与工具验证基线中的失效链接。
- `文件分类整理报告.md` 顶部补充历史归档说明（其描述的是 2026-12-17 中文布局，清单 CSV 已移至本地 `.private/`）。
- 为 3 条早期 Lakera 会话（thingularity / first-level / second-level）补标 `execution_mode: "fast"` 并追加 Addendum，说明其为自检记录、不计入正式指标；未改旧结论。
- `memory/data/index/README.md` 修正 `meta.json` → `challenge.json`、`series_id` → `group_id` 与 `check_repo.py` 拼写。
- `tooling/tools/README.md` 增加路径基准说明（相对 `tooling/`，根目录 `.venv` 为本地 junction）。

### Changed
- `GitHub仓库萌新使用指南.docx` 转为 `project-docs/github-newbie-guide.md` 并移除 Word 二进制，便于 diff/评审。
- 新增 Lakera Agent Breaker 批次题目元数据 `memory/data/splits/train/ai-security/lakera-2026-ai-security-agent-breaker-sweep/challenge.json` 与 `challenges.csv` 对应一行（覆盖 first-level / second-level / harder 三条会话）。

### Schema
- `session_schema_version: 1`
- `challenge_schema_version: 1`
- `tool_log_schema_version: 1`
