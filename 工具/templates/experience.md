---
schema_version: 1
experience_id: "EXP-YYYYMMDD-<slug>"
title: ""
category: web              # web | reverse | pwn | crypto | forensics | misc | mobile | ...
source_sessions: []       # 必填：关联的 session_id 列表
technique_ids: []         # 可关联的 technique slug
failure_ids: []
author: ""                # 显示名/Agent 标识，勿写敏感信息
created_at: "YYYY-MM-DD"
status: draft             # draft | reviewed | verified | deprecated
confidence: low           # low | medium | high（基于证据强度）
tags: []
applicable_when: ""
not_applicable_when: ""
---

# 经验：<一句话标题>

## 1. 一句话结论

<!-- 用一句话写清可复用的经验，不要写“细心一点”这类空话。 -->

## 2. 来源与情境

- 来源会话（`source_sessions`）：
- 题目/环境特征：
- 原始问题与初始误区：

## 3. 适用条件

- 何时应该想到它（触发信号/证据）：
- 前提与成本：

## 4. 操作步骤（可复现）

1. 
2. 
3. 

## 5. 证据

<!-- 命令、脚本路径、验证结果、耗时对比；不要放明文 flag/敏感数据 -->

## 6. 失效条件与反例

- 什么时候不适用：
- 已验证的反例或边界：

## 7. 迁移与练习建议

- 可迁移题型：
- 推荐练习/自测：

## 8. 评审

- 评审人/日期：
- 评审结论：draft / reviewed / verified
- 后续修订记录：
