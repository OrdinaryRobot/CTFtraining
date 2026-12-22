# Web（TODO）

> 状态：**TODO — 本工作区尚无 Web 方向的实测训练沉淀；不编造战法与答案。**

- 目标平台（来自 README 训练清单，仅作选题参考）：攻防世界、NSSCTF、PortSwigger Web Security、CTFshow。
- 首次刷题前：按 `references/workflow.md` 选题/查重/建 session（`split: train`）。
- 解题后用实测证据补全本文件（适用信号、步骤、失效条件、证据会话、脱敏 payload），不要从网上抄 writeup 冒充闭卷。

## TODO 子主题

- [ ] 信息泄露 / 源码与备份
- [ ] SQL 注入（联合/报错/盲注/时间盲注）
- [ ] XSS / CSRF / SSRF
- [ ] 文件上传 / 文件包含 / 路径穿越
- [x] 反序列化 / 模板注入（PHP unserialize / POP chain，2026-12-22 远程 lab 实测）
- [ ] 认证、JWT、越权
- [ ] 请求走私 / 缓存投毒等进阶

## 实测沉淀：PHP unserialize / POP chain

> 证据：远程授权 lab `47.109.152.168`（`~/ctf-lab/challenges/php-unserialize-lab` 与 `php-pop-chain-lab`）；PHP 8.3.6；`flag_sha256` 见下，不输出明文 flag。

### 适用信号

- 应用对用户可控字符串调用 `unserialize()`（无 `allowed_classes` 限制，或限制不足）。
- 源码中类含 `__wakeup()` / `__destruct()` / `__toString()` 等 magic method，且 magic method 内部有可被利用的函数调用/回显/文件读取。

### 关键点与步骤

1. **private/protected 属性名要写成序列化专用名**：private 属性为 `\0ClassName\0prop`；长度要按该字符串字节数（含两个 `\0`）计算，否则 `unserialize()` 在偏移处报错。
2. **直接调用注入（`php-unserialize-lab`）**：`Person::__wakeup()` 里 `$func($arg)`，可令 `name=file_get_contents`、`page=flag.txt` 读同目录 flag。序列化模板：
   `O:6:"Person":2:{s:12:"\0Person\0name";s:17:"file_get_contents";s:12:"\0Person\0page";s:8:"flag.txt";}`
3. **POP chain（`php-pop-chain-lab`）**：`Cache->__destruct()` → `TemplateEngine->render()` → 字符串拼接触发 `FileReader->__toString()` → `file_get_contents()`。用 PHP 自己 `serialize()` 构造对象比手写长度更稳：
   `FileReader('flag2.txt')` → `TemplateEngine($fr)` → `Cache($te)`，再 `unserialize(serialize($c))`。
4. **验证方式**：本地 `php -r` / 临时脚本复现 magic-method 链；用 `strip_tags`/`hash("sha256",$flag)` 只输出长度与 SHA-256，不回显 flag。

### 证据（脱敏）

- `php-unserialize-lab` flag 长度 46，`flag_sha256=8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb`。
- `php-pop-chain-lab` flag 长度 44，`flag_sha256=05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`。

### 失效/注意

- `unserialize` 第二参数 `allowed_classes` 会限制可反序列化的类；限制到不含可利用 magic 的类时，POP chain 失效（`php-pop-chain-lab/safe.php` 即此防御）。
- PHP 8.3 中若 `__toString()` 抛异常或返回类型不符（`Path cannot be empty` 等），先检查序列化长度/属性名，而不是怀疑链本身。

