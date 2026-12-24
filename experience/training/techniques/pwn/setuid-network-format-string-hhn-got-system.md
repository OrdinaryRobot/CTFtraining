---
schema_version: 1
technique_id: "pwn/setuid-network-format-string-hhn-got-system"
name: "网络服务格式字符串：%hhn 覆写 strlen@GOT 为 system"
category: pwn
subcategory: "setuid/format-string-got"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；No/Partial RELRO 可写 GOT；ASLR 可预测/已泄漏"
  - "程序把用户输入当作 printf/snprintf 的 format string，且输出长度上限足够容纳计数序列"
  - "后续会调用被覆盖的 GOT 函数，其参数可为可控字符串（如 strlen(outbuf)）"
tools: ["objdump", "python3", "socket", "sshpass"]
verified_on: "2026-12-22"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-pwn-maze8-exploit"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, format-string, got-overwrite, hhn, network, i386, overthewire, maze]
---

# 技巧：网络服务格式字符串：`%hhn` 覆写 `strlen@GOT` 为 `system`

## 1. 一句话说明

先用 `%p` 扫描找出输入缓冲区在 vararg 中的偏移，再把 GOT 目标地址放在缓冲区对齐位置，用 `%<arg>$<width>c` 控制输出计数并按计数升序 `%hhn` 逐字节写入 `system` 地址；随后程序调用被改写的 `strlen(outbuf)` 就变成 `system(outbuf)`，执行 outbuf 中的命令。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | `snprintf(buf, size, input)` / `printf(input)`；GOT 可写（No/Partial RELRO）；后续以可控字符串调用某 GOT 函数；ASLR=0 或已有泄漏 |
| 前提 | 公开授权 wargame/自建靶场；输出缓冲足够大以容纳所需计数（本关 0x200）；输入长度 ≤ 0x1ff |
| 失效/不适用 | Full RELRO、ASLR 未泄漏、输出缓冲太小无法达到计数值、输入被过滤/无后续调用点 |
| 常见误判 | 把指针表放在缓冲区太靠前导致 format string 超长；忽略输出上限 0x200；`%n`/`%hn` 需要的计数值超过缓冲上限（改用 `%hhn` 逐字节与 +256 升序）；命令后面的空白/指针字节要放在 `#` 注释后 |

## 3. 侦察与确认

1. 反汇编找 `snprintf/printf` 参数顺序（本关 `snprintf(outbuf,0x200,buf)`，第 3 个参数来自用户输入）；
2. 用 `AAAAAAAA|%130$p|...` 探测偏移，找到 `buf[0]` 对应 arg134；
3. 查 GOT 地址（readelf -r：strlen@0x804b288）与 libc 符号地址（ASLR=0 时直接算 `system`）；
4. 确认输出缓冲/输入上限（0x200 / 0x1ff）。

## 4. 步骤（最小可复现）

1. 选指针表偏移 `P`（如 0x100，使 format 串长度 ≤P 且 arg index = 134 + P/4）；
2. 输出前缀放 shell 命令并以 `#` 注释后续填充：`cat /etc/maze_pass/maze9 > /tmp/mz8_out; chmod 644 /tmp/mz8_out #`；
3. 目标字节按输出计数升序写：本关 `system=0xf7dc0ce0`，字节顺序 GOT+2(0xdc=220)、GOT+0(0xe0=224)、GOT+3(0xf7=247)、GOT+1(0x0c=268 mod 256)；
4. 用 `%<arg>$<delta>c` 把累计输出计数推到目标值，再 `%<arg>$hhn` 写入；
5. 发送 payload；`snprintf` 返回后 `strlen(outbuf)` 触发 `system(outbuf)`；读取命令写出的文件并验证下一层登录。

```python
# 核心计数与写法（节选）
fmt = bytearray(b"cat /etc/maze_pass/maze9 > /tmp/mz8_out; chmod 644 /tmp/mz8_out #")
# ... %198$<w>c%198$hhn ... padding to P=0x100 ... + ptrs(GOT+2,GOT+0,GOT+3,GOT+1)
```

## 5. 验证方法

- 成功：命令写出的文件可读（本关 `PW:` 后 10 字节密码），SHA-256 稳定，且能登录 `maze9`（`uid=15009`）。
- 失败典型：返回原文（无格式符生效/偏移错）、`snprintf` 输出被截断、程序在 `%n` 处崩溃、GOT 写入后未调用目标函数。
- 证据强度：OverTheWire Maze level 8 公开 wargame 实测（调整偏移后成功；自检无独立验证员）。

## 6. 变体与边界

- 变体：`%hn` 写 2 字节；ASLR 开启时先用 `%p`/`%s` 泄漏 libc 与栈；覆盖 `free`/`atoi` 等其他 GOT 项；`printf` 网络服务直接返回。
- 防护：Full RELRO、PIE+ASLR、fortify/格式字符串检查、非可写 GOT；
- 合规：仅用于公开授权 wargame/自建靶场。

## 7. 证据

- `verified_on`：2026-12-22
- 来源会话：`20261222-overthewire-pwn-maze8-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=5b38a9b498893a93ea141b7e4c2dbd363648c74079eefcd5411cde38b0bc6376`；登录 maze9 返回 `uid=15009(maze9)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-8/maze8`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261222-overthewire-maze8-formatstring`
- 相关技巧：`pwn/setuid-stack-overflow-fake-FILE-got-write`
- 变更：2026-12-22 初稿（lead，OverTheWire Maze8）
