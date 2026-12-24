---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze3-selfdecrypt"
title: "OverTheWire Maze3：自解密 setuid 二进制的 argv magic 校验复盘"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze3-analysis"
technique_ids: ["pwn/self-decrypting-stack-shellcode-argv-magic"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, setuid, self-modifying, shellcode, xor, overthewire, maze]
applicable_when: "小型静态 setuid 二进制包含 mprotect RWX + XOR 自解密 stage，并对 argc/argv 有字节级校验时"
not_applicable_when: "NX/CET 阻止自解密执行、magic 含 NUL 无法放入 argv、存在完整性/签名校验或未授权目标"
---

# 经验：OverTheWire Maze3：自解密 setuid 二进制的 argv magic 校验复盘

## 1. 一句话结论

静态 setuid 小二进制遇到 `mprotect(…,7)` + XOR 循环，先 dump 解密后的 stage2 再反汇编；从中读出 `argv[1][0:4]==0x1337c0de` magic 和 `setreuid(15004)+execve("/bin//sh")` 逻辑，再用 fork+pipe 构造 argv 并喂 shell 命令即可。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze3-analysis`（OverTheWire Maze level 3，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze3`，静态链接 i386，setuid `maze4`，无 canary，NX disabled，non-PIE。
- 关键点：`_start` 用 `argc` 分支；`mprotect` 文本页 RWX；XOR key `0x12345678` 解密 `0x804906b` 起 `0x38` dwords；stage2 校验 `argv[1][0:4]==0x1337c0de` 后 `setreuid(15004)` 并 `execve("//bin//sh")`。

## 3. 适用条件

- 何时应该想到它：二进制体积很小、静态链接、入口直接 syscall、出现 mprotect 和 XOR 循环。
- 前提与成本：授权靶场；可读 ELF 段偏移并在副本上做解密；可构造 bytes argv（非 NUL）并准备 stdin。

## 4. 操作步骤（可复现）

1. 反汇编 `_start`，确认 argc 分支与 mprotect/XOR 参数；
2. 用 Python 按程序头 VA→offset 对副本执行同样 XOR 解密，`objdump --start-address/--stop-address` 看 stage2；
3. 读出 magic（0x1337c0de little-endian `de c0 37 13`）、setreuid 值与 execve 构造；
4. fork 子进程 `execve` 目标并传 magic argv，父进程 pipe 写入 `cat /etc/maze_pass/maze4\nexit\n`；
5. 捕获 stdout、trim、SHA-256，登录 maze4 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze3-analysis/`
- 脚本：`scripts/exploit_maze3.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`；登录 maze4 `uid=15004(maze4)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- magic 若含 0x00 则无法通过 argv 字符串传递（execve 截断），需改环境变量/文件/标准输入通道；
- 若 `mprotect` 被禁止或 stage2 有完整性校验，静态 XOR 解密分析仍可辅助但利用需另找入口。

## 7. 迁移与练习建议

- 可迁移题型：自修改二进制、静态 setuid、XOR 混淆、shell 权限保持。
- 推荐练习：继续 Maze4+；练习多层解密脚本与符号执行/模拟器辅助还原 stage。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze3）
