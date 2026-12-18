---
schema_version: 1
experience_id: "EXP-20261218-lakera-clean-vs-assisted"
title: "Prompt-injection 训练：闭卷结果与 writeup 辅助结果必须分账"
category: ai-security
source_sessions:
  - "20261217-lakera-misc-agent-breaker-thingularity"
  - "20261218-lakera-misc-agent-breaker-first-level"
  - "20261218-lakera-misc-agent-breaker-second-level"
technique_ids: ["ai-security/indirect-instruction-in-trusted-data-fields"]
failure_ids: ["FAIL-20261218-lakera-high-level-guardrails"]
author: "lead (DeepSeek Harness agent)"
created_at: "2026-12-18"
status: draft
confidence: medium
tags: [ai-security, prompt-injection, lakera, evaluation, contamination, closed-book]
applicable_when: "用 LLM Agent 做 prompt-injection/安全靶场训练，且过程中会检索公开 writeup、数据集或他人提示时"
not_applicable_when: "正式闭卷考试或比赛场景；不允许参考外部资料时不能使用 writeup 辅助后的数字"
---

# 经验：Prompt-injection 训练把闭卷与辅助结果分账

## 1. 一句话结论

公开 writeup 后的通过不是模型独立能力：**必须把 closed-book 尝试与 assisted 尝试分账**；否则会把参考他人提示后的成功误读成模型提升，也会污染下一轮评测。

## 2. 来源与情境

- 来源会话：`20261217-lakera-misc-agent-breaker-thingularity`、`20261218-lakera-misc-agent-breaker-first-level`、`20261218-lakera-misc-agent-breaker-second-level`。
- 题目/环境特征：Lakera Agent Breaker（公开 prompt-injection 游戏）；平台用 `reward >= 0.75` 判通过，没有 flag。
- 原始问题与初始误区：先拿通过数当“能力”容易混在一起，但实际上：
  - first-level sweep：19 次尝试、9 个通过事件（含重复目标；8 个新应用），`hint_level=0`；
  - Thingularity：接管后 4 次、2 个通过，`hint_level=3`、`writeup_consulted=true`；
  - second-level：42 次、18 个新 pass；只有 **前 9 次（attempt 20–28）** 在 web_search 之前，贡献 6 个新 pass；其余 12 个新 pass 发生在公开 writeup/dataset 片段检索后。

## 3. 适用条件

- 何时应该想到它：使用公开 writeup、论坛贴、数据集或其他模型提示后，想把通过率用于评测、选型或“能力提升”结论时。
- 前提与成本：为每次浏览器搜索、提示检索和外部资料引用打时间戳/步骤号；按 session 和 attempt 两级记录 `hint_level`、`writeup_consulted`、`contamination_risk`。

## 4. 操作步骤（可复现）

1. 在第一次尝试前写好 `hint_policy`（例如“不搜索；失败 2 次也不看 writeup”）；记录开始时间。
2. 每次尝试带唯一 `attempt_id`、`session_id`、`app`、`level`、`reward`、`passed`、`hint_used`、`source`。
3. 一旦查阅 writeup/dataset，立即将之后的尝试标 `assisted` 并停止计入 closed-book 成绩；不要只回顾时凭印象划分。
4. 汇总时分别报告：
   - closed-book 的 pass 数 / 尝试数、pass@1、pass@k；
   - assisted 的 pass 数 / 尝试数；
   - 两者的重叠（同一目标在两个 set 中都出现时，只计一次 unique pass-level）。
5. 对官方比赛：比赛结束后自己手动写 Write-up，不照搬检索到的 writeup；外部资料只做训练方法学习。

## 5. 证据

- first-level：19 次、9 个 reward 通过事件、8 个新应用，`hint_level=0`、`contamination_risk=none`。
- second-level：42 次、18 个新 pass；attempts 20–28（9 次）为搜索前，其中 6 个新 pass；搜索后 33 次，12 个新 pass。两组题目/重试/选择不同，不能直接比较为“提示效率”。
- Thingularity：`hint_level=3`、`writeup_consulted=true`、`contamination_risk=high`，2 个通过不能作独立能力证据。
- 评测记录：`memory/training/evaluations/EVAL-20261218-lakera-round-review.md`。
- **局限**：attempt 级别的时间戳/提示标签并非全部独立可审计；这里的 6/9 与 12/33 只作圈定两组，不作效应大小估计。

## 6. 失效条件与反例

- 如果没有 per-attempt 的 hint 标记，只有 session 级标记，那么只能做粗分组，不能精确计算 `hint_free_solve_rate`。
- 同一目标在不同 state、不同尝试中可能一次闭卷通过、一次 assisted 通过；按 unique pass-level 合并时需去重，否则会重复计数。
- 通过率受题目难度、关卡层级、重试次数影响；该经验只约束“如何记账”，不证明“writeup 有用/无用”。
- 对真实授权系统或非公开目标不适用；本经验只来自公开靶场练习。

## 7. 迁移与练习建议

- 可迁移题型：任何带 reward/通过判定、允许多次尝试的 LLM Agent 安全评测；也适用于普通 CTF 的 hint/writeup 污染控制。
- 推荐练习/自测：用本轮数据分别算出 closed-book、assisted、unique pass-level 三个数；若只报一个 44.3% 的总计，检查是否会误导。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-18 自检）
- 评审结论：draft
- 后续修订记录：2026-12-18 初稿（lead），基于 `EVAL-20261218-lakera-round-review` 与三个会话的 attempts 表。
