---
schema_version: 1
technique_id: "web/php-unserialize-callable-property"
name: "PHP unserialize 可调用私有属性（魔术方法动态调用）基础利用"
category: web
subcategory: "php-deserialization/pop-style"
status: draft
confidence: low
prerequisites:
  - "公开授权靶场或自建教学靶场；有 PHP 源码可读"
  - "入口存在 unserialize($_POST[...]) 且未启用 allowed_classes / 签名校验"
  - "类中存在魔术方法或业务方法，把可控属性作为函数名/参数调用"
tools: ["php-cli", "python3", "curl"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-selflab-web-php-unserialize-pop-call"
references: []
tags: [web, php, unserialize, deserialization, pop-style, synthetic]
---

# 技巧：PHP unserialize 可调用私有属性（魔术方法动态调用）基础利用

## 1. 一句话说明

当 `unserialize()` 接收用户输入且类的魔术方法（如 `__wakeup`/`__destruct`）会把某个属性当函数名调用、另一个属性当参数时，可以构造带私有属性名的序列化对象，把危险函数（如 `system`）和命令传进去，实现命令回显或读取受保护文件。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 源码出现 `unserialize($_POST/​$_GET[...])`；类中存在 `$func = $this->name; $func($this->page);` 或 `call_user_func`、`__call` 等动态调用 |
| 前提 | 授权/自建靶场；PHP 版本可生成/解析该对象；危险函数未被禁用 |
| 失效/不适用 | `allowed_classes => false`、白名单类、HMAC/签名校验、`__wakeup` 先校验属性或直接抛异常、`disable_functions` 禁用 `system/exec` 等 |
| 常见误判 | 只试 `/flag` 或只看环境里 `GZCTF_FLAG=no_flag` 之类占位符，未确认 flag 真实位置；误把序列化字符串长度算错（私有属性名含 `\0` 字节） |

## 3. 侦察与确认

1. 读源码/反编译，找出 `unserialize()` 入口与所有类定义；
2. 定位魔术方法（`__wakeup`、`__destruct`、`__toString`、`__invoke` 等）及可触发的函数调用/文件操作；
3. 确认属性名与可见性：`private $name` 序列化后名为 `\0ClassName\0name`，长度 `s:<len>` 必须计入 NUL 字节；
4. 先用安全命令（如 `echo TEST`）验证回显位置，再读目标文件；确认 flag 不在 `/flag` 或环境占位符中。

## 4. 步骤（最小可复现）

1. 在自建靶场中创建 `Person` 类：
   ```php
   class Person {
       private $name;
       private $page;
       public function __wakeup() {
           $func = $this->name;
           $func($this->page);
       }
   }
   ```
2. 构造序列化对象（Python 生成时注意 NUL 字节与长度）：
   ```text
   O:6:"Person":2:{s:12:"\0Person\0name";s:6:"system";s:12:"\0Person\0page";s:<len>:"cat <flag-path>";}
   ```
3. 以表单 `person=<payload>` POST 到目标 URL，读取响应回显；
4. 脚本中仅保存/输出 flag 的 SHA-256，不把明文 flag 写入仓库；排除 `/flag` 缺失、`GZCTF_FLAG=no_flag` 占位符等干扰。

## 5. 验证方法

- 成功：响应中出现命令输出（如 `<pre>` 内 flag），脚本计算的 SHA-256 与预置值一致。
- 失败典型：`unserialize(): Error at offset`（长度错误）、class not found、`allowed_classes` 限制、命令被禁用、无回显需换文件读取/外带通道。
- 证据强度：本技巧仅在 **synthetic 自建靶场** 单个案例中验证（D1，闭卷，自检）；不是真实赛题战绩。

## 6. 变体与边界

- 变体：`__destruct`/`__toString`/`__call`/`__invoke` 触发；多步 POP 链；`call_user_func`/可变函数调用；读文件函数替代命令执行。
- 防护：`allowed_classes`、对象白名单、入口签名/加密、`disable_functions`、输入长度和字符过滤。
- 合规：仅用于公开授权靶场/自建教学环境；禁止用于未授权真实系统。

## 7. 证据

- `verified_on`：2026-12-21（synthetic self-hosted，`confidence: low`）
- 来源会话：`20261221-selflab-web-php-unserialize-pop-call`
- 关键数字：payload SHA-256 `7d295ddc53cf091f302a49a0a8504989ff988c0a7f3675b947ecebf5eadd3391`；合成 flag SHA-256 `8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb`；solver `matches_expected=True`。
- 注意：自建靶场结果不计入真实题目评测成功率；未做独立复验。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-synthetic-php-unserialize`
- 相关技巧：无
- 变更：2026-12-21 初稿（lead，synthetic lab）
