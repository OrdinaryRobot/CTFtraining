---
schema_version: 1
experience_id: "EXP-20261222-overthewire-maze7-shentsize"
title: "OverTheWire Maze7：可控 ELF e_shentsize 栈溢出与双份 payload 复盘"
category: pwn
source_sessions:
  - "20261222-overthewire-pwn-maze7-exploit"
technique_ids: ["pwn/setuid-elf-shentsize-stack-overflow"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [pwn, setuid, elf, stack-overflow, shellcode, overthewire, maze]
applicable_when: "解析文件格式的程序直接把文件内长度字段作为 read 长度读入固定栈 buffer，且保护较弱时"
not_applicable_when: "存在 canary/NX/ASLR 且未泄漏、read 有长度校验或无法提供输入文件时"
---

# 经验：OverTheWire Maze7：可控 ELF e_shentsize 栈溢出与双份 payload 复盘

## 1. 一句话结论

ELF section header 解析器把 `e_shentsize` 直接当 `read` 长度且无边界检查时，放大它就得到栈溢出；`loop i<=e_shnum` 的内含等号会多读一次，所以在 `e_shoff` 和 `e_shoff+e_shentsize` 放两份 payload 才能保留最后的 saved ret 覆盖。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-pwn-maze7-exploit`（OverTheWire Maze level 7，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze7`，setuid `maze8`，i386 ELF，无 canary，NX disabled/stack executable，non-PIE。
- 关键点：main 读 0x34 字节 ELF 头传 e_shoff/e_shentsize/e_shnum/e_shstrndx；Print_Shdrs 循环 `read(fd, ebp-0x3c, e_shentsize)`；saved ret 在 buffer + 0x40；ASLR=0；gdb 测得 buffer=0xffffdd84。

## 3. 适用条件

- 何时应该想到它：解析文件格式的 setuid 工具把文件字段直接当长度/索引；有 `read` 到固定栈 buffer；无 canary。
- 前提与成本：授权 wargame；能测栈地址；需先布置前置 heap/string 解析所需的合法字段。

## 4. 操作步骤（可复现）

1. 构造 ELF 头：`e_shoff=0x40`、`e_shentsize=0x200`、`e_shnum=1`、`e_shstrndx=0`；
2. 在 `0x40` 和 `0x40+0x200` 各放一份 0x200 字节 payload；payload 0x10=STR_OFF、0x14=8，0x40=`buf+0x100`；
3. payload+0x100 放 open/read/write `/etc/maze_pass/maze8` 的 shellcode；文件 0x600 放 `PWN\0`；
4. 运行 `/maze/maze7 /tmp/mz7elf`，捕获输出，SHA-256，登录 maze8 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-pwn-maze7-exploit/`
- 脚本：`scripts/exploit_maze7.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=4df5d4057204cf3c9e358abb20f9aa19909be3bf4a4473aa4bbf8bb4b26bef30`；登录 maze8 `uid=15008(maze8)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 若只写一份 payload，第二次 read 会从 e_shoff+E 读到文件 END/别的数据，覆盖掉第一次的返回地址；
- 前置 heap 解析若 `sh_offset/sh_size` 未指向合法文件数据，会在溢出前崩溃。

## 7. 迁移与练习建议

- 可迁移题型：文件格式解析器栈溢出、可控读长度、循环上界 off-by-one。
- 推荐练习：继续 Maze8；练习可控偏移多阶段数据。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，OverTheWire Maze7）
