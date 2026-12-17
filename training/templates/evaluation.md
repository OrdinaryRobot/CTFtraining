---
schema_version: 1
evaluation_id: "EVAL-YYYYMMDD-<scope>"
scope: ""                 # weekly | monthly | milestone | ablation
split: validation         # validation | test
started_at: ""
ended_at: ""
model: ""
prompt_version: ""
tools_snapshot: ""
evaluators: []
n_total: 0
n_valid: 0
n_solved: 0
n_verified_reproduced: 0
solve_rate: null
hint_free_solve_rate: null
first_submit_accuracy: null
median_minutes_solved: null
mean_minutes_solved: null
tool_selection_accuracy: null
tool_effectiveness: null
experience_reuse_rate: null
reproducibility_rate: null
failure_recurrence_rate: null
weighted_score: null
status: draft             # draft | reviewed | published
---

# 评测记录：<范围/日期>

## 1. 评测设计（事先固定）

- 目的/假设：
- 题目集合与 split（逐题 `challenge_id`）：
- 冻结版本/commit：
- 时间盒与提示策略：
- 模型/温度/token/工具快照：
- 评分方式与排除标准：
- 预先注册的主指标：

## 2. 总览

| 指标 | 值 | n / 分母 | 备注 |
|---|---:|---:|---|
| 解题成功率 |  |  | `verified_solved / valid_attempts` |
| hint-free 解出率 |  |  | 无提示解决数 / 解决数 |
| 首次提交正确率 |  |  |  |
| 中位耗时（分钟） |  |  | solved；另报 IQR |
| 平均耗时（分钟） |  |  | solved |
| 工具选型准确率 |  |  | 评审抽样口径 |
| 工具调用有效率 |  |  | 产生新证据的调用 / 总调用 |
| 经验复用率 |  |  | 引用且验证有贡献 / 解决数 |
| 可复现率 |  |  | 独立复现通过 / 声称解决 |
| 失败复发率 |  |  | 与上周期对比 |
| 加权得分 |  |  | D1..D5 权重 1,2,3,4,6 |

## 3. 分桶结果（按 category × difficulty）

| category | difficulty | attempted | solved | solve_rate | median_minutes | notes |
|---|---:|---:|---:|---:|---:|---|
|  |  |  |  |  |  |  |

## 4. 失败主题与案例

- 失败分类分布：
- 代表案例（失败记录链接）：
- 复现的旧问题：

## 5. 结论与下一步

- 结论（含不确定性/样本量限制）：
- 是否达到预设阈值：
- 回归/退步项：
- 下一轮只改的 1–2 个变量：

## 6. 证据

- 会话列表：
- 原始索引/统计脚本/提交：
- 评审：
