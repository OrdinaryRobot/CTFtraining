## 变更摘要

<!-- 用 1–3 句说明这个 PR 做了什么、为什么。 -->

## 变更类型

- [ ] `session`：新增/追加一次训练记录
- [ ] `exp` / `technique` / `failure`：经验、技巧或失败复盘
- [ ] `data`：题目元数据、split、索引
- [ ] `tools` / `ci`：工具、依赖或 CI 配置
- [ ] `docs`：规范/文档
- [ ] `fix`：修复

## 关联

- Session ID / Experience ID / Issue：
- 题目来源（公开 URL/平台/年份）：
- 影响范围（是否涉及 test split、指标、模板 schema、依赖锁定）：

## 作者自检

- [ ] 只改了与本次变更相关的文件；未覆盖/删除他人历史记录
- [ ] 已运行 `ctf-python tooling\scripts\check_repo.py --strict` 且通过
- [ ] 涉及工具变更时已运行 `tooling\scripts\verify-tools.ps1` 并记录了结果
- [ ] 训练记录字段完整（来源、题型、难度、初始思路、工具、失败原因、最终解法、耗时、可复用经验）
- [ ] `tool-log.jsonl` 为合法 JSONL，已脱敏；无 token、cookie、私钥、个人隐私
- [ ] 无明文 flag、无未公开赛题答案、无未授权目标数据
- [ ] 无大二进制/附件/虚拟环境/工具下载包；题目元数据仅含轻量信息
- [ ] 结论可复现（给出命令/脚本/证据）；未解或失败已如实标注
- [ ] `schema`/模板变更已升版本并在 `CHANGELOG.md` 记录迁移说明

## 验证证据

<!-- 贴关键命令/结果摘要（脱敏）。 -->

```text
<commands and observed results>
```

## 评审人检查

- [ ] 来源与分类/难度/split 合理
- [ ] 可复现性与验证证据充分
- [ ] 无隐私/敏感信息/许可证问题
- [ ] 不破坏既有记录与指标口径
