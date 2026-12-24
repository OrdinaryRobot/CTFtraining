---
schema_version: 1
experience_id: "EXP-20261221-synthetic-php-unserialize"
title: "自建 PHP 反序列化靶场：从私有属性序列化到动态函数调用的复盘"
category: web
source_sessions:
  - "20261221-selflab-web-php-unserialize-pop-call"
technique_ids: ["web/php-unserialize-callable-property"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: low
tags: [web, php, unserialize, pop-chain, synthetic]
applicable_when: "有 PHP 源码、unserialize 输入可控、魔术方法把属性当函数名/参数调用时"
not_applicable_when: "存在 allowed_classes 白名单、签名校验、__wakeup 校验或危险函数被禁用时；或未授权目标"
---

# 经验：自建 PHP 反序列化靶场：从私有属性序列化到动态函数调用的复盘

## 1. 一句话结论

PHP 反序列化题先看**魔术方法里如何使用可控属性**；私有属性名必须写成 `\0Class\0prop` 且长度包含 NUL 字节；flag 位置要用占位符/文件存在性检查确认，最后用 SHA-256 做闭环验证。

## 2. 来源与情境

- 来源会话：`20261221-selflab-web-php-unserialize-pop-call`（synthetic 自建靶场，D1，授权远程 lab）。
- 环境：PHP 8.3 内置服务器 127.0.0.1:8081；`Person` 私有属性 `$name`/`$page`；`__wakeup` 执行 `$func = $this->name; $func($this->page);`。
- 关键现象：`/flag` 不存在；环境变量 `GZCTF_FLAG=no_flag` 是占位符；真实合成 flag 在实验室 `flag.txt`。

## 3. 适用条件

- 何时应该想到它：看到 `unserialize()` 用户输入、对象属性被当作可调用函数/参数、或 POP 链 gadget。
- 前提与成本：可读源码；能构造精确长度序列化字符串；仅限授权自建/公开靶场。

## 4. 操作步骤（可复现）

1. 读源码画属性→魔术方法→sink 链；
2. 用 Python 构造 `O:6:"Person":2:{s:12:"\0Person\0name";s:6:"system";s:12:"\0Person\0page";s:<len>:"cat <path>";}`；
3. POST 到表单字段 `person`，检查 `<pre>` 回显；
4. 先用 `printenv GZCTF_FLAG` 与 `test -f /flag` 排除占位符；再读真实 flag 文件；
5. 脚本只输出 flag SHA-256，并与预置哈希比对（`matches_expected=True`）。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-selflab-web-php-unserialize-pop-call/`
- 脚本：`scripts/solve.py`
- 证据：`artifacts/attempts.md`、`tool-log.jsonl`；合成 flag SHA-256 `8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb`；payload SHA-256 `7d295ddc53cf091f302a49a0a8504989ff988c0a7f3675b947ecebf5eadd3391`。
- **局限**：synthetic 自建靶场，非真实比赛题；自检无独立验证员，不计入正式指标。

## 6. 失效条件与反例

- 目标使用 `allowed_classes` 白名单/签名校验时，该基础对象直接注入不成立；
- 没有回显时需考虑写文件/带外/DNS 等替代通道（授权环境）；
- 只检查 `/flag` 或环境占位符会误判“失败”，应先确认 flag 存放位置。

## 7. 迁移与练习建议

- 可迁移题型：源码可见的 PHP 反序列化、简单 POP 链、CTF Web 教学题。
- 推荐练习/自测：在自建靶场增加 `__destruct` + 字符串拼接型的多步 gadget 链，并加上 `allowed_classes` 过滤做对照实验。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，synthetic lab）
