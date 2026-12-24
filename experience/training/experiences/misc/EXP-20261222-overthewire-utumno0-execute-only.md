---
schema_version: 1
experience_id: "EXP-20261222-overthewire-utumno0-execute-only"
title: "OverTheWire Utumno0：execute-only 二进制内存 dump 取密码复盘"
category: misc
source_sessions:
  - "20261222-overthewire-misc-utumno0-execute-only-memory-dump"
technique_ids: ["misc/execute-only-binary-memory-dump-ld-preload"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [misc, reverse, linux, execute-only, ld-preload, utumno, overthewire]
applicable_when: "遇到无读权限但可执行的二进制、且非 setuid 以便 LD_PRELOAD 生效时"
not_applicable_when: "setuid/setgid 目标忽略 LD_PRELOAD、静态链接、或环境禁止注入/加载自定义库；未授权目标"
---

# 经验：OverTheWire Utumno0：execute-only 二进制内存 dump 取密码复盘

## 1. 一句话结论

execute-only 程序不能直接 `cat/cp/objdump`，但它运行时内存里有完整映像：用非 setuid 版本运行并 `LD_PRELOAD` 一个构造函数直接把 `0x08048000..` 的内存 `write` 到 `/tmp`，`strings` 即可找到隐藏的 `password:` 字段。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-misc-utumno0-execute-only-memory-dump`（OverTheWire Utumno level 0，overall difficulty 4/10）。
- 目标：`/utumno/utumno0`，32 位 ELF，mode `0110` execute-only，运行仅 `puts("Read me! :P")`；`/utumno/utumno0_hard` 是 setuid utumno1 版本。
- 现象：`cp/objdump/ltrace` 读文件报 Permission denied；`gdb` 无法加载；strace 只能看到它写 12 字节字符串。

## 3. 适用条件

- 何时应该想到它：需要读取 execute-only 文件；同一二进制有非 setuid 版本可用；能编译同架构共享库。
- 前提与成本：授权 wargame/自建环境；需知道映射区间（非 PIE 固定 0x08048000，PIE 可解析 `/proc/self/maps`）。

## 4. 操作步骤（可复现）

1. 编写 `LD_PRELOAD` 构造函数 `open("/tmp/ut0_dump.bin")` + `write(out,(void*)0x08048000,0x4000)`；
2. `gcc -m32 -shared -fPIC dump_utumno0.c -o /tmp/dump0pre.so`；
3. `LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null`；
4. `strings /tmp/ut0_dump.bin` 找 `password: <secret>`；
5. 将密码仅保存本地 gitignored `.private/`，计算 SHA-256，登录 utumno1 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-misc-utumno0-execute-only-memory-dump/`
- 脚本：`scripts/dump_utumno0.c`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：dump 16384 字节；`secret_len=10`、`flag_sha256=264d2d71df66ac361df74f21819aaa7f4bea340ccd83d582684e61a89bcf53c4`；登录 utumno1 `uid=16001(utumno1)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 对 `utumno0_hard`（setuid）直接 LD_PRELOAD 不会加载自定义库（secure-execution 忽略 LD_PRELOAD）；
- 若 `.so` 架构不匹配或目标静态链接，构造函数不运行。

## 7. 迁移与练习建议

- 可迁移题型：execute-only 读取、内存镜像分析、LD_PRELOAD/注入基础。
- 推荐练习：PIE 场景下在构造函数中解析 `/proc/self/maps` 动态 dump。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，OverTheWire Utumno0）
