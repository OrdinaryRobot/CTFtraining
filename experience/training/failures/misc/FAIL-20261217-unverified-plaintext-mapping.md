---
schema_version: 1
failure_id: "FAIL-20261217-unverified-plaintext-mapping"
session_id: "20261217-rwctf6-misc-truth-of-plain"
title: "未先做 CRC 校验，映射大小写冲突导致 ZIP 密码误判"
category: misc
failure_types: ["F-VERIFY", "F-HYP"]
primary_type: F-VERIFY
time_lost_minutes: 3
created_at: "2026-12-17"
author: "lead (DeepSeek Harness agent)"
related_technique_ids: ["misc/lightsocks-http-known-plaintext"]
recurrence_count: 0
---

# 失败复盘：未先做 CRC 校验，映射大小写冲突导致 ZIP 密码误判

## 1. 发生了什么（只写事实与证据）

- 会话/步骤：`20261217-rwctf6-misc-truth-of-plain`，步骤 6–8。
- 预期：恢复 Lightsocks 替换表后，从 `/key` 明文直接读出的 32 位密码可以解压 `Secret.zip`。
- 实际：`zipfile` 返回 `Bad password for file 'key'`；进一步用 `zlib.crc32` 对账发现 `/key` 明文与 ZIP 条目 `key` 的 CRC32 不一致。原因是 cipher 0x2d 被误映射为小写 `s`（已有 0x45→`s`，同一明文字符对应两个密文字节）；修正为 `S` 后 CRC 变为 `0x89164568` 完全匹配。
- 证据：`tool-log.jsonl` steps 7–8；record §4。

## 2. 5 Whys

1. 为什么 ZIP 解压失败？给的 32 位密码不对或明文有误。
2. 为什么明文有误？人工 infer 的替换表把一个 cipher 字节按上下文猜成了 `s`，未发现它与既有映射冲突。
3. 为什么没更早发现？恢复映射后立即进入解密尝试，没有先用 `key` 条目的 CRC32/长度验证候选明文。
4. 为什么现有流程没阻止？流程没有“已知明文先过 CRC 门禁”的硬检查；脚本只打印文本，未自动检查映射一对一。
5. 可行动的根本原因：把候选明文当成了可信输入；缺少目标元数据驱动的验证门。

## 3. 反事实：如果重来

- 最早可改变决策的时点：解出 `/key` HTTP 响应后、尝试 ZIP 解密之前。
- 最小必要证据：`zipinfo.CRC == zlib.crc32(body)` 且 `len(body)==file_size`；映射表 `len(set(M.values())) == len(M)`。
- 当时应做的替代动作：先自动验 CRC；发现不匹配且存在重复 plain 值时，不猜密码，直接复查 crib/映射。

## 4. 最小改进行动

- [ ] 在所有已知明文/解密任务中，加一个 `assert crc32(candidate)==target.CRC` 或 SHA-256 门禁；不匹配不进入攻击/解压步骤。
- [ ] 检查解密/替换表：输出映射冲突列表，冲突非空必须人工复核。

## 5. 预防检查（下次开始前）

- [ ] 对照目标元数据（CRC、文件大小、压缩方法、条目名）确认候选明文字节数。
- [ ] 若目标为 ZipCrypto，先确认已知明文对应的是压缩后的流（raw deflate），并按同一算法重压、比对长度。
- [ ] 任何“密码错误”先怀疑自己的解密映射/编码，再考虑换算法或攻击。

## 6. 关联与复发跟踪

- 关联技巧：`misc/lightsocks-http-known-plaintext`
- 关联经验：`EXP-20261217-known-plaintext-crc-gate`
- 复测：下次同类 task 先用 `zlib.crc32`/zipfile CRC 做一次检查；复发一次则更新此失败记录（不覆盖旧记录）。
- 复发次数：0（截至 2026-12-17）
