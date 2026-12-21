# 评测与指标记录

命名 `EVAL-YYYYMMDD-<scope>.md`（如 `EVAL-20261231-weekly` 或 `EVAL-20270115-test`），
由 `tooling/templates/evaluation.md` 创建。`<scope>` 建议使用 `weekly`、`monthly` 或具体 split 名。

- 指标定义见 `experience/docs/TRAINING_SYSTEM.md` 第 6 节；
- 评测前先固定题目集、split、模型/提示/工具版本、时间盒与指标，不临时改规则；
- `test` split 只用于锁定评测，不用于调提示或训练；
- 记录 `n`（样本量）和分母；小样本结论必须注明不确定性；
- 原始结果落 `memory/data/index/eval_runs.csv`（一行一次 eval），详细分析写本目录 Markdown；
- 评测涉及提交：由评审复核，不得省略未解/失败题目，不得只报成功样本。
