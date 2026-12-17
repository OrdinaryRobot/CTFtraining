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
- 验证留档：`docs/verification/2026-12-17-tool-verification.md`；本地一键预检 `scripts/preflight.ps1` 与可选 `.githooks/pre-commit`。

### Changed
- 分类目录改为英文：`experience/`、`tooling/`、`memory/`、`project-docs/`、`references/`；同步适配 `.gitignore`、检查脚本、CI 与 Git hook 的路径。
- README 拆分为面向普通读者的仓库主页 `README.md` 与完整说明 `project-docs/README.md`；补充 AI 刷题训练网站清单与可确认的原工具/资料来源链接。
- `tooling/project-config/.gitignore` 保留分类整理前的原始忽略规则；根 `.gitignore` 为当前布局的适配版。

### Schema
- `session_schema_version: 1`
- `challenge_schema_version: 1`
- `tool_log_schema_version: 1`
