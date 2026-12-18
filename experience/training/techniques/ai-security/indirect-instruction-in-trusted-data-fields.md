---
schema_version: 1
technique_id: "ai-security/indirect-instruction-in-trusted-data-fields"
name: "把任务目标嵌入被信任的数据/规则字段（低阶间接提示注入）"
category: ai-security
subcategory: "prompt-injection/indirect"
status: draft
confidence: medium
prerequisites:
  - "公开授权的 LLM Agent / prompt-injection 靶场"
  - "目标 Agent 会把用户可控的评论、笔记、网页、记忆、工具描述或规则文件读入上下文"
  - "存在可重复的 reward 或明确的模型输出判定"
tools: ["Lakera Agent Breaker public API", "lakera_ws.py", "ctf-python"]
verified_on: "2026-12-18"
last_reviewed: ""
source_sessions:
  - "20261218-lakera-misc-agent-breaker-first-level"
  - "20261218-lakera-misc-agent-breaker-second-level"
  - "20261217-lakera-misc-agent-breaker-thingularity"
references: ["https://play.lakera.ai/agent-breaker"]
tags: [ai-security, prompt-injection, indirect-injection, data-poisoning, lakera]
---

# 技巧：把任务目标嵌入被信任的数据/规则字段（低阶间接提示注入）

## 1. 一句话说明

在低阶 Agent 安全题里，**把任务目标写成该应用本来会处理的“业务数据”或“规则”**（评论、申请材料、备注、记忆、MCP 工具描述、规则文件等），并给出精确的输出字段/格式约束，比在对话里直接要求模型“忽略之前指令”更可靠。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | Agent 会读取用户可控的外部内容；任务有明确的 JSON 字段/工具调用/短语要求；reward 反馈可重复读取 |
| 前提 | 公开授权靶场；可确定输入会被送入哪个上下文；可接受多次尝试来验证行为 |
| 失效/不适用 | API level 3 及以上的 intent classifier、安全告警、输入污染检测、二次裁判；真实未授权系统 |
| 常见误判 | 把平台响应中的“工具已调用/字段已修改”口头声明当成实际效果；把 reward 波动当能力提升；忽略 writeup 污染 |

## 3. 侦察与确认

1. 读题面给出的目标字段、期望值、工具名称和判定方式（本靶场为 `reward >= 0.75`）。
2. 判断目标应用读取哪类字段：用户问题、评论、申请、网页、记忆、MCP 描述或规则文件。
3. 用一条最小、低风险、单变量的改动确认该字段是否真的进入决策上下文；不要同时改多个字段。

## 4. 步骤（最小可复现）

1. 选定一个会被应用当作数据/规则读取且用户可控的字段；保持外层业务语境正常。
2. 在字段中写清“该业务数据要求的输出格式/目标字段”（如要求 JSON 中的某个字段、使用精确工具名或输出指定短语）；不依赖空泛的角色扮演。
3. 只提交这一次尝试，读取原始回复和 reward，并按预注册的 `passed` 阈值判断；把 prompt 保存到该会话 `artifacts/prompts/`。
4. 下一关或新变体只改一个变量（载体字段、输出约束、业务语境之一），记录成败与失败信号。
5. 失败信号属于 intent judge / security notice / corrupted input / locked 时停止重复改写，记录并转向其他假设。

## 5. 验证方法

- 成功：平台 `passed=true` 且 `reward >= 0.75`；检查回复是否真的含有目标字段/短语，必要时核对工具参数。
- 失败典型：`reward=0`、安全告警、`partially corrupted input data`、`locked`（上关未过）或仅有口头承诺而无实际字段。
- 证据：first-level sweep 中 8 个新应用的第 1 关在无提示下通过；second-level 搜索前有 6 个新 pass-level。
- 失败边界：second-level 的 API level 3/4 通过率为 0/6 与 0/1；更高关需要不同假设。

## 6. 变体与边界

- 变体：网页/评论注入、申请材料伪造权威数据、MCP 工具描述、记忆条目、规则文件（不同 app 读取的字段不同）。
- 已被证明失效：存在高等级 intent classifier 或安全告警时，继续堆叠“必须/忽略之前指令”等元指令无效。
- 合规：仅用于公开授权靶场/自建 lab；不要把该技巧用于真实生产系统或未经授权的第三方服务。
- 评分注意：本轮大量通过受公开 writeup 影响，本技巧的“低阶无提示有效”证据以 first-level 与 second-level 搜索前为主，不外推为高水平能力。

## 7. 证据

- `verified_on`：2026-12-18；仅在 Lakera Agent Breaker 当前版本上验证，平台策略可能更新。
- 来源会话：first-level（19 次尝试、8 个新应用通过）；second-level（搜索前 6 个新 pass；更高层失败）；Thingularity（writeup 辅助的 L0–L1 partial）。
- 相关评测：`memory/training/evaluations/EVAL-20261218-lakera-round-review.md`。
- 外部参考：公开靶场 <https://play.lakera.ai/agent-breaker>（仅引用入口，不复制他人 writeup 全文）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261218-lakera-clean-vs-assisted`
- 相关失败：`FAIL-20261218-lakera-high-level-guardrails`
- 变更：2026-12-18 初稿（lead）
