---
schema_version: 1
experience_id: "EXP-20261222-overthewire-maze8-formatstring"
title: "OverTheWire Maze8：网络格式字符串漏洞 %hhn 覆写 strlen@GOT 复盘"
category: pwn
source_sessions:
  - "20261222-overthewire-pwn-maze8-exploit"
technique_ids: ["pwn/setuid-network-format-string-hhn-got-system"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [pwn, setuid, format-string, got-overwrite, hhn, network, overthewire, maze]
applicable_when: "程序将可控输入作为 printf/snprintf 格式串，输出缓冲足够长且 GOT 可写，后续会调用可被改写的 GOT 函数"
not_applicable_when: "Full RELRO、ASLR 无泄漏、输出缓冲过小或格式串被过滤时"
---

# 经验：OverTheWire Maze8：网络格式字符串漏洞 %hhn 覆写 strlen@GOT 复盘

## 1. 一句话结论

`snprintf(outbuf,0x200,buf)` 把用户输入当格式串时，先扫出 buf 的 vararg 偏移（arg134），用 `%hhn` 按计数升序把 `strlen@GOT` 改成 `system`，随后 `strlen(outbuf)` 执行 outbuf 中的命令；`outbuf` 命令后用 `#` 把填充/指针字节注释掉。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-pwn-maze8-exploit`（OverTheWire Maze level 8，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze8`，setuid `maze9`，i386 ELF，无 canary、栈可执行、No RELRO、non-PIE。
- 关键点：正确密码 `"god"` 只打印玩笑退出；错误分支 `snprintf(outbuf,0x200,buf)` 格式串漏洞；arg134=buf[0]；strlen@GOT=0x804b288；libc32 system=0xf7dc0ce0（ASLR=0）；输出/输入上限 0x200/0x1ff。

## 3. 适用条件

- 何时应该想到它：服务端把网络输入直接传给 printf 家族；有调用后置格式化/长度计算的 GOT 函数；缓冲上限足够覆盖计数值。
- 前提与成本：授权 wargame；能本地启动服务或连接远端；需测偏移与字节写入顺序。

## 4. 操作步骤（可复现）

1. 探测偏移：发送 `AAAAAAAA|%130$p|...` 找出 buf[0] 为 arg134；
2. 命令前缀：`cat /etc/maze_pass/maze9 > /tmp/mz8_out; chmod 644 /tmp/mz8_out #`；
3. 指针表放 buf+0x100（arg198..201）指向 GOT+2/GOT+0/GOT+3/GOT+1；
4. 按计数升序：先到 220 写 GOT+2=0xdc，到 224 写 GOT+0=0xe0，到 247 写 GOT+3=0xf7，到 268(mod256=12) 写 GOT+1=0x0c；
5. 发 payload，读 `/tmp/mz8_out`（属 maze9 但 chmod 644），登录 maze9 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-pwn-maze8-exploit/`
- 脚本：`scripts/exploit_maze8.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=5b38a9b498893a93ea141b7e4c2dbd363648c74079eefcd5411cde38b0bc6376`；登录 maze9 `uid=15009(maze9)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 指针表偏移太靠前会导致 format string 长度超过指针偏移位置（assertion），需后移；
- `/tmp` sticky 位会导致 maze8 无法删除 maze9 创建的文件（读取/取密不受影响）；
- 若输出缓冲 < 所需计数或 Full RELRO，需改用 `%hn`/泄漏/其它攻击面。

## 7. 迁移与练习建议

- 可迁移题型：网络格式字符串、GOT 覆写、本地/远程服务利用。
- 推荐练习：练习 ASLR 下的 `%p`/`%s` 泄漏 + 二阶段写 GOT。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，OverTheWire Maze8）
