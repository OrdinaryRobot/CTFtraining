# 自建 PHP 反序列化两连（Web）题解

- **题目**：Synthetic PHP labs（自建靶场，GZCTF 风格合成 flag）
- **类型**：Web / 反序列化 / POP 链
- **关卡**：① `php-unserialize-pop-call`（D1）② `php-pop-chain-multistep`（D2）
- **结果**：两关均打通，solver 比对 SHA-256 通过；`safe.php` 边界验证符合预期
- **定位**：反序列化入门 → 进阶 POP 链，配套自建环境可无限复现

---

## 1. 关卡一：__wakeup 动态调用（D1）

**漏洞**：`Person` 类源码：

```php
class Person {
    private $name; private $page;
    public function __wakeup() { $this->name($this->page); }
}
unserialize($_POST['person']);   // 无任何校验
```

`__wakeup()` 在反序列化完成后自动触发，`$this->name($this->page)` 把属性当**函数名**调用——经典的“动态调用 + 反序列化”POP 起点。

**利用**：构造序列化对象，`name=system`、`page=cat flag.txt`：

```
O:6:"Person":2:{s:13:"\0Person\0name";s:6:"system";s:13:"\0Person\0page";s:14:"cat flag.txt";}
```

POST 到靶场，命令输出回显在 `<pre>` 里。

**注意**：私有属性的序列化名带 NUL（`\0类名\0属性名`），手搓 payload 时必须写对，否则属性赋不进去。

| 生僻词 | 含义 |
|---|---|
| POP | Property-Oriented Programming，利用现成类的“魔术方法”拼出调用链 |
| unserialize | PHP 把序列化字符串还原成对象的函数 |
| __wakeup | 反序列化完成时自动调用的魔术方法 |
| O:6:"Person" | 序列化对象记法：O:类名长度:类名:属性数 |

---

## 2. 关卡二：三层嵌套 POP 链（D2）

**漏洞**：三个类构成链——

| 类 | 魔术方法 | 动作 |
|---|---|---|
| Cache | `__destruct` | 调 `$this->engine->render()` |
| TemplateEngine | `__toString`（render 里字符串化） | 读 `$this->template` |
| FileReader | `__toString` | `file_get_contents($this->filename)` |

**利用**：三层嵌套序列化：

```
Cache(engine=TemplateEngine(template=FileReader(filename=flag2.txt)))
```

POST 后触发链：`__destruct → render → __toString → file_get_contents`，flag 回显。

**边界验证**：`safe.php` 用 `unserialize($s, ['allowed_classes' => ['Cache','TemplateEngine']])`——`FileReader` 变成 `__PHP_Incomplete_Class`，链断，返回 HTTP 500 且无 flag。这说明「白名单限制可反序列化类」确实是有效缓解。

| 生僻词 | 含义 |
|---|---|
| __destruct | 对象销毁时自动调用的魔术方法 |
| __toString | 对象被当字符串使用时触发 |
| allowed_classes | unserialize 第二参数，限制能还原哪些类 |
| __PHP_Incomplete_Class | 被白名单挡下后生成的“残缺对象”占位类型 |

---

## 3. 通用解题套路（反序列化三步）

1. **读类**：找魔术方法（`__wakeup/__destruct/__toString/__call`…）里的可控调用/文件/命令入口。
2. **串链**：把多个类像搭积木一样嵌套，让一次 unserialize 触发到底。
3. **绕防护**：
   - `allowed_classes` 白名单 → 找白名单内的危险类，或确认链上有类被挡；
   - `phar://` 反序列化 → 可绕过部分 `unserialize` 过滤（本靶场未用到，但真实题高频）。

---

## 4. 建议修复

- 永远不要 `unserialize` 用户输入；换 `json_decode`。
- 必须用时：`allowed_classes` 白名单 + 类里禁止“属性当回调/命令”。
- 危险函数（`system`/`exec`/`file_get_contents`）不得出现在会被序列化的类的方法里。
