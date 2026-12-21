---
schema_version: 1
experience_id: "EXP-20261217-known-plaintext-crc-gate"
title: "已知明文先过 CRC 门禁：映射冲突是逐字节错误信号"
category: misc
source_sessions: ["20261217-rwctf6-misc-truth-of-plain"]
technique_ids: ["misc/lightsocks-http-known-plaintext"]
failure_ids: ["FAIL-20261217-unverified-plaintext-mapping"]
author: "lead (DeepSeek Harness agent)"
created_at: "2026-12-17"
status: draft
confidence: medium
tags: ["known-plaintext", "zipcrypto", "crc32", "verification", "bkcrack"]
applicable_when: "准备做已知明文攻击或解密，候选明文可以被目标自带的 CRC/SHA 等校验字段验证时"
not_applicable_when: "目标没有完整性字段，或候选明文本来就不确定"
---

# 经验：已知明文先过 CRC 门禁

## 1. 一句话结论

把候选明文喂给 bkcrack/解密工具之前，先用它与目标条目的 CRC32/SHA 等哈希对账；**若同一明文字符可由两个不同 cipher 字节解出，说明映射已自相矛盾**，不要再猜密码或换工具。

## 2. 来源与情境

- 来源会话：`20261217-rwctf6-misc-truth-of-plain`
- 题目/环境特征：Lightsocks 字节替换 HTTP 流量 + ZipCrypto 加密 ZIP（RWCTF 6th "The truth of Plain"）。
- 原始问题与初始误区：人工从 HTTP 上下文恢复替换表后，直接把叙述里的 32 位提示当外层 ZIP 密码，`Bad password` 后一度怀疑提示或加密算法；随后发现 `/key` 明文 CRC 与 ZIP `key` 条目不一致。

## 3. 适用条件

- 触发信号：已拿到候选明文、目标有 CRC32/SHA-256/长度等可核对值；或明文来自人工/上下文恢复的字符映射。
- 前提与成本：需知道对应条目的原始 CRC/大小；成本一次本地哈希计算。

## 4. 操作步骤（可复现）

1. 读取目标元数据：`zipfile.ZipInfo.CRC`、`file_size`（本会话为 `key` 条目：CRC `0x89164568`，2008 字节）。
2. 对候选明文求 `zlib.crc32(body)` 并比长度；不一致时停止攻击。
3. 检查替换表是否一对一：`len(set(M.values())) == len(M)`；发现冲突（如本会话 `0x2d` 与 `0x45` 都解成 `s`）立即修表并回到步骤 2。
4. CRC 匹配后，再用相同压缩算法/参数重压出长度与目标条目匹配的字节流，才提交给 bkcrack。

## 5. 证据

- 脚本：`memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`
- 关键结果：修复 `0x2d -> 'S'` 后 `len(body)=2008`、`crc32(body)=0x89164568` 与 ZIP `key` 条目一致；raw deflate 长度 1032B；bkcrack 恢复 keys 并成功解密。
- 日志：`memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/tool-log.jsonl` steps 8–11。

## 6. 失效条件与反例

- 目标没有 CRC/SHA 或不是已知明文攻击场景：此门禁不适用，改用多源校验。
- CRC 碰撞/被篡改数据：CRC 匹配是必要非充分；仍需解压 CRC、格式检查或独立复现。
- 明文来自合法压缩器时，不同 zlib/Info-ZIP 版本可能产生不同压缩流；应以长度、CRC、实际 bkcrack 成功为准。

## 7. 迁移与练习建议

- 可迁移题型：ZipCrypto 已知明文、流量替换密码、任何“先还原明文再解密”的题。
- 推荐练习/自测：手工恢复替换表后，先算 CRC 再回答“能否直接攻击”；把“映射冲突数”为 0 作为提交前检查。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-17 自检）
- 评审结论：draft
- 后续修订记录：2026-12-17 初稿（lead）；2026-12-20 修正目录迁移后的旧路径（内容未变）
