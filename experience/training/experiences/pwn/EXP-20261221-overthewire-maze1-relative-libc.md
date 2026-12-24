---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze1-relative-libc"
title: "OverTheWire Maze1：DT_NEEDED 相对路径 libc.so.4 劫持复盘"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze1-relative-libc-hijack"
technique_ids: ["pwn/setuid-relative-shared-lib-hijack"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, setuid, ld.so, shared-library, overthewire, maze]
applicable_when: "setuid 二进制 DT_NEEDED 使用 ./相对路径共享库且可从可写 cwd 启动时"
not_applicable_when: "使用绝对路径 RUNPATH、安全加载策略阻止相对库、cwd 不可控或架构不匹配；非授权目标"
---

# 经验：OverTheWire Maze1：DT_NEEDED 相对路径 libc.so.4 劫持复盘

## 1. 一句话结论

`readelf -d` 看到 `NEEDED ./libc.so.4` 就应立刻想到相对库劫持：在可写目录放自定义同架构共享库，从该目录运行 setuid 程序，`DT_INIT` 构造函数即以高权限执行；注意 constructor 输出在 main 之前拼接。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze1-relative-libc-hijack`（OverTheWire Maze level 1，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze1`，setuid `maze2`，i386 ELF，non-PIE；`DT_NEEDED` 为 `./libc.so.4`、`libc.so.6`；main 仅 `puts("Hello World!")`。
- 游戏服务器 `/maze` 不可写，但程序可从 `/tmp/maze1work` 运行，cwd 可写。

## 3. 适用条件

- 何时应该想到它：readelf/objdump 看到相对 NEEDED 或 RPATH；setuid 且可从任意目录启动。
- 前提与成本：授权公开 wargame；可编译对应架构 .so（本关 `gcc -m32 -shared -nostdlib -fPIC -Wl,-init,myinit`）。

## 4. 操作步骤（可复现）

1. `readelf -d maze1` 确认 `NEEDED ./libc.so.4`；
2. 编译 32 位 libc.so.4：构造函数 open/read/write `/etc/maze_pass/maze2`；
3. base64 传输到游戏服务器 `/tmp/maze1work/`；`cd` 后运行 `/maze/maze1`；
4. 输出为 `密码\nHello World!\n`；按 `Hello World!` 前后切分取密码，计算 SHA-256，登录 `maze2` 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze1-relative-libc-hijack/`
- 源码：`scripts/libc_so4.c`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b`；登录 maze2 `uid=15002(maze2)`、`LOGIN_OK`。
- 局限：公开 wargame 单次自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 第一次解析误把 `Hello World!` 拼进密码（constructor 先于 main 输出），应以程序固定字符串切分。
- 若安全加载器忽略相对路径库或程序需绝对路径运行且 cwd 不可写，则无法劫持。

## 7. 迁移与练习建议

- 可迁移题型：setuid 库路径劫持、LD_PRELOAD 限制绕过、ELF 动态链接分析。
- 推荐练习：继续 Maze2+；尝试 `DT_INIT_ARRAY` 及自定义 `puts` 符号覆盖。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze1）
