# 数据规范

本目录（仓库内路径 `memory/data/`）管理题目元数据与 split。**不在 Git 中保存题目附件、原题全文、作者 writeup 或 flag 明文。** 下文目录树以本目录为根（如 `data/raw/` 即 `memory/data/raw/`）。

## 1. 主方案：先 split，再按题型分桶

```text
data/
├── splits/
│   ├── train/<category>/<challenge_id>/challenge.json
│   ├── validation/<category>/<challenge_id>/challenge.json
│   └── test/<category>/<challenge_id>/challenge.json
├── index/challenges.csv      # 总索引（辅助检索；也可过滤出 by-category/by-difficulty 视图）
├── index/eval_runs.csv       # 评测结果索引
├── schema/challenge.schema.json
├── templates/challenge.json
├── raw/                      # 本地题目附件（忽略，不入库）
└── quarantine/               # 不可信文件隔离区（忽略，不入库）
```

- `category` ∈ `web / reverse / pwn / crypto / forensics / misc / mobile / blockchain / osint / ai-security`；
- `split` ∈ `train / validation / test`；
- `challenge_id = <platform>-<year>-<category>-<slug>`，全小写 ASCII/数字/连字符；
- 临时需要“按题型”“按难度”的视图时，从 `index/challenges.csv` 过滤生成，不维护多份手改副本。

## 2. split 的语义与防泄漏

| split | 能做什么 | 不能做什么 |
|---|---|---|
| `train` | 学习、写经验、调提示、构造训练样本 | 当作最终无偏评测 |
| `validation` | 策略选择、早停、误差分析 | 并入训练/泄漏进隐藏测试 |
| `test` | 冻结后的最终评测 | 调参、提示、训练、提前看解法 |

目标比例约 70/15/15（按 category × difficulty 分层，样本少时记录实际分布）。**同一赛事/系列/变体/
仅改 flag 的克隆题必须同 split**；以来源、附件 SHA-256、题面/代码指纹去重。test 集冻结后变更需
提案和维护者批准，不得悄悄改标签。

## 3. 题目元数据字段（challenge.json）

必填：`schema_version`、`challenge_id`、`title`、`source`、`category`、`difficulty`、`split`、`group_id`、
`license`、`source_url`。

推荐：`event_year`、`subcategory`、`tags`、`attachments`（`name`、`sha256`、`size_bytes`、`license`）、
`description_summary`（自己写的摘要，非原题全文）、`added_by`、`added_at`、`split_locked_at`、`notes`。

**禁止**在元数据中存明文 flag、真实凭据或他人个人数据。附件只在 `raw/` 本地保存，文件名+哈希记入
`attachments`；推送前确认没有 `memory/data/raw/` 进入 Git。

## 4. 索引文件

- `index/challenges.csv`：一行一题，列为
  `challenge_id,title,source,event_year,category,subcategory,tags,difficulty,split,group_id,license,source_url,attachments_sha256,added_at,added_by,notes`
  （模板/标签内不要用未转义逗号）；
- `index/eval_runs.csv`：一行一次评测，列为
  `evaluation_id,date,scope,split,model,prompt_version,n_total,n_valid,n_solved,solve_rate,median_minutes,tool_selection_accuracy,experience_reuse_rate,report_path`。

新增题目时：先用模板创建 `challenge.json` 并放入对应 `split/category`，再向 `challenges.csv` 追加一行；
运行 `ctf-python tooling\scripts\check_repo.py --strict`。

## 5. raw / quarantine 安全规则

- `raw/`：合法授权的题目附件，只本地保存，由 `.gitignore` 忽略；每个文件记录 SHA-256 与来源/许可；
- `quarantine/`：来源不明的可疑文件，先静态检查/杀毒；绝不直接执行；永不入库；
- 大文件（内存、磁盘镜像、PCAP、APK、ELF/PE）不提交；如确需公开可分发材料，先确认许可证并使用
  外部链接/哈希引用，不要用 Git LFS 规避审查。
