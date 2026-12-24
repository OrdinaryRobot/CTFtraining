---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze5-input-invert"
title: "OverTheWire Maze5：逐字节变换反推 key 与 PTY 交互 shell 复盘"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze5-exploit"
technique_ids: ["pwn/setuid-input-transform-invert-pty-shell"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, setuid, input-validation, pty, overthewire, maze]
applicable_when: "setuid 程序对固定长度输入做可逆逐字节变换校验，通过后 setreuid+system('/bin/sh') 时"
not_applicable_when: "校验含哈希/非线性耦合、无 shell 可用、或 seccomp 限制 execve/open；非授权目标"
---

# 经验：OverTheWire Maze5：逐字节变换反推 key 与 PTY 交互 shell 复盘

## 1. 一句话结论

先把校验函数的逐字节变换写成公式，再选让 username 项归零的输入反推 key；与 `scanf`+`system("/bin/sh")` 的 setuid 程序交互时用 PTY 分步输入，避免 stdio 预读吃掉 shell 命令。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze5-exploit`（OverTheWire Maze level 5，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze5`，setuid `maze6`，i386 ELF，canary/NX/non-PIE。
- 关键逻辑：读取 8 字符 Username/Key；`ptrace(PTRACE_TRACEME)`；`foo` 从 `"printlol"` 变换 `buf[i]=init[i]-(2*i+username[i]-0x41)` 并要求 `key[i]==buf[i]`；通过后 `setreuid(geteuid,geteuid)` + `system("/bin/sh")`。

## 3. 适用条件

- 何时应该想到它：小函数对用户名做位置相关减法/异或后与 key 比较；存在反调试但可静态分析。
- 前提与成本：授权 wargame；可反汇编；可用 Python PTY 交互。

## 4. 操作步骤（可复现）

1. 反汇编 `foo` 得公式和初始串 `"printlol"`；
2. 选 `username="AAAAAAAA"`（`0x41` 抵消 `-0x41`），算 `key="ppehlbc^"`；
3. Python `pty.fork()` 启动程序，依次读提示发送 username、key；
4. 等 shell 出现后发送 `printf 'PW:'; cat /etc/maze_pass/maze6; echo; exit`，解析 `PW:` 后 10 字符；SHA-256 并登录 maze6 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze5-exploit/`
- 脚本：`scripts/exploit_maze5.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=d13f01c860ba51ceae50354a2c3f1edd32792f9cd5b2888da3cbb2acbcf7586f`；登录 maze6 `uid=15006`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 直接用管道喂全部输入可能因 stdio 缓冲导致 `/bin/sh` 收不到命令——用 PTY 解决；
- 若变换公式含 `username` 无法归零的项或非线性，纯手工反推不够，需要 z3/暴力搜索。

## 7. 迁移与练习建议

- 可迁移题型：setuid 输入校验逆向、PTY 交互自动化、反调试绕过分析。
- 推荐练习：继续 Maze6+；练习 z3 求解多字节约束与更复杂 PTY 交互。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze5）
