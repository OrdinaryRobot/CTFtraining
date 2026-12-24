---
schema_version: 1
technique_id: "web/php-pop-chain-nested-gadgets"
name: "PHP 多步 POP 链：从 __destruct 到 __toString 的嵌套对象构造"
category: web
subcategory: "php-deserialization/pop-chain"
status: draft
confidence: low
prerequisites:
  - "公开授权靶场或自建教学靶场；有 PHP 源码"
  - "入口存在 unserialize($_POST[...])，且 allowed_classes 未限制 gadget 类"
  - "存在可串联的魔术方法（__destruct -> 方法调用 -> __toString/__call -> 文件/命令 sink）"
tools: ["php-cli", "python3", "curl"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-selflab-web-php-pop-chain-multistep"
references: []
tags: [web, php, unserialize, pop-chain, gadget-chain, synthetic]
---

# 技巧：PHP 多步 POP 链：从 __destruct 到 __toString 的嵌套对象构造

## 1. 一句话说明

多步 POP 链要从魔术方法（如 `__destruct`）开始，沿“对象属性 → 方法调用 → 字符串转换/回调 → sink”画出调用图，再**从末端 gadget 往入口反向组装**嵌套序列化对象；私有属性名要用 `\0Class\0prop` 且长度计入 NUL 字节。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 源码中有 `unserialize()` 可控输入；存在 `__destruct`/`__wakeup`/`__toString`/`__call` 等魔术方法；对象属性可控制调用目标或文件名 |
| 前提 | 授权/自建靶场；类可自动加载；`allowed_classes` 未排除 gadget 类 |
| 失效/不适用 | `allowed_classes` 白名单（非白名单类变 `__PHP_Incomplete_Class`，链在类型转换处中断）、签名/HMAC 校验、`__wakeup` 先校验、禁用文件/命令函数 |
| 常见误判 | 嵌套对象长度或私有属性名写错；只构造单层而不满足中间层类型要求；忽略 `__destruct` 在请求结束时才触发 |

## 3. 侦察与确认

1. 在源码中搜索 `__destruct`、`__wakeup`、`__toString`、`__call`、`__invoke`、`file_get_contents`、`system`、`include`；
2. 画调用链：例如 `Cache::__destruct → engine->render → 字符串拼接 template → FileReader::__toString → file_get_contents(filename)`；
3. 核对每个私有属性的名字和长度：`\0Cache\0engine`(13)、`\0TemplateEngine\0template`(24)、`\0FileReader\0filename`(20)；
4. 检查 `unserialize` 第二参数 `allowed_classes` 是否限制类。

## 4. 步骤（最小可复现）

1. 自建靶场类（简版）：
   - `Cache::__destruct()` 调 `$this->engine->render()`；
   - `TemplateEngine::render()` 输出 `"...".$this->template`；
   - `FileReader::__toString()` 返回 `file_get_contents($this->filename)`。
2. 反向组装嵌套序列化字符串（Python 生成时用 `\x00` 表示 NUL）：
   ```text
   O:5:"Cache":1:{s:13:"\0Cache\0engine";O:14:"TemplateEngine":1:{s:24:"\0TemplateEngine\0template";O:10:"FileReader":1:{s:20:"\0FileReader\0filename";s:<len>:"<flag_path>";}}}
   ```
3. 以 `cache=<payload>` POST 到 `/`，检查响应中 `rendered` 区域；
4. 用 `allowed_classes` 端点跑同一 payload 观察 `HTTP 500` / 无 flag，记录防御边界。

## 5. 验证方法

- 成功：响应回显 `file_get_contents` 内容，脚本计算的 SHA-256 与预置匹配（本 synthetic 例 `flag_sha256=05606675...`）。
- 失败典型：`__PHP_Incomplete_Class`/类型错误 500、`unserialize` offset 错误、无 `__destruct` 触发、被过滤器拦截。
- 证据强度：**synthetic 自建靶场**单例验证（D2，自检）；不是真实赛题战绩。

## 6. 变体与边界

- 变体：`__wakeup` 入口、`__call` 动态函数、`__invoke`、`phar://` 反序列化、写文件/回显/带外通道。
- 防御：`allowed_classes`、类白名单、签名/加密、`__wakeup` 校验、禁用危险函数。
- 合规：仅用于公开授权或自建教学靶场，不用于未授权系统。

## 7. 证据

- `verified_on`：2026-12-21（synthetic self-hosted，confidence low）
- 来源会话：`20261221-selflab-web-php-pop-chain-multistep`
- 关键数字：payload SHA-256 `57875222385a2491bb613cd446b84b9b8b1b41960f52814d32fe13fcd7f8aea2`；flag SHA-256 `05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`；主端点 200/match；safe.php 500/NO_FLAG。
- 注意：自建 synthetic，不计正式指标；无独立复验。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-synthetic-php-pop-chain`
- 相关技巧：`web/php-unserialize-callable-property`
- 变更：2026-12-21 初稿（lead，synthetic lab）
