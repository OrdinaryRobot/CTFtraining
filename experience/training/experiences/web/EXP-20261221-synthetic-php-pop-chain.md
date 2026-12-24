---
schema_version: 1
experience_id: "EXP-20261221-synthetic-php-pop-chain"
title: "自建 PHP 多步 POP 链复盘：反向组装嵌套序列化对象与 allowed_classes 边界"
category: web
source_sessions:
  - "20261221-selflab-web-php-pop-chain-multistep"
technique_ids: ["web/php-pop-chain-nested-gadgets", "web/php-unserialize-callable-property"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: low
tags: [web, php, unserialize, pop-chain, synthetic]
applicable_when: "PHP 源码中 unserialize 可控且存在可串联魔术方法（__destruct/__wakeup/__toString/__call）时"
not_applicable_when: "allowed_classes 白名单、签名校验、__wakeup 提前校验或危险函数被禁用；未授权目标"
---

# 经验：自建 PHP 多步 POP 链复盘：反向组装嵌套序列化对象与 allowed_classes 边界

## 1. 一句话结论

多步 POP 链先画调用图再从末端 gadget 反向组装嵌套对象，注意私有属性名 `\0Class\0prop` 的长度；`allowed_classes` 会把非白名单类变成 `__PHP_Incomplete_Class`，直接切断链。

## 2. 来源与情境

- 来源会话：`20261221-selflab-web-php-pop-chain-multistep`（synthetic 自建靶场，D2，授权远程 lab）。
- Gadget 链：`Cache::__destruct()` → `TemplateEngine::render()` → 字符串拼接触发 `FileReader::__toString()` → `file_get_contents(flag2.txt)`。
- 对照端点：`safe.php` 使用 `allowed_classes => ['Cache','TemplateEngine']`，排除 `FileReader`。

## 3. 适用条件

- 何时应该想到它：有源码、`unserialize()` 用户输入、对象属性控制方法目标/文件名、魔术方法可串联。
- 前提与成本：授权/自建靶场；能正确生成多层序列化字符串（NUL 字节与长度）。

## 4. 操作步骤（可复现）

1. 搜索魔术方法与危险 sink，画 `入口 → 中间对象 → 末端对象 → sink` 链路；
2. 从末端往入口构造：`FileReader(filename=flag2.txt)` 包进 `TemplateEngine(template=...)` 再包进 `Cache(engine=...)`；
3. POST `cache=<payload>` 到 `/`；`__destruct` 在请求结束时触发，flag 回显；
4. 脚本只输出 SHA-256 并比对；对 `/safe.php` 验证 `allowed_classes` 导致 500/无 flag。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-selflab-web-php-pop-chain-multistep/`
- 脚本：`scripts/solve.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 合成 flag SHA-256：`05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`
- payload SHA-256：`57875222385a2491bb613cd446b84b9b8b1b41960f52814d32fe13fcd7f8aea2`
- **局限**：synthetic 自建，非真实赛题；自检无独立验证员，不计正式指标。

## 6. 失效条件与反例

- `allowed_classes` 排除末端类 → `__PHP_Incomplete_Class` 不能转字符串，链中断（本 lab `/safe.php` HTTP 500）。
- 有 `__wakeup` 校验或签名时，基础对象注入不成立；需要先绕过校验或找其他 gadget。

## 7. 迁移与练习建议

- 可迁移题型：源码可见的 PHP 反序列化、多步 POP 链、CTF Web 教学题。
- 推荐练习：增加 `__call`/`__invoke` 与 `phar://` 触发场景；练习从源码自动搜索 gadget 链。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，synthetic lab）
