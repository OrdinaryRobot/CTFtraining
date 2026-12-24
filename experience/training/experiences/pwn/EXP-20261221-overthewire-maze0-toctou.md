---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze0-toctou"
title: "OverTheWire Maze0：access→open 的 setuid TOCTOU 竞争复盘"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze0-toctou-race"
technique_ids: ["pwn/setuid-toctou-access-open-race"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, setuid, toctou, race-condition, overthewire, maze]
applicable_when: "setuid 程序对固定可写路径先 access/stat 检查，再切 euid 后 open/read 同一路径时"
not_applicable_when: "使用 O_NOFOLLOW、基于 fd 的校验、路径不可控或权限模型不同；非授权目标"
---

# 经验：OverTheWire Maze0：access→open 的 setuid TOCTOU 竞争复盘

## 1. 一句话结论

先 `access()` 再 `setresuid()`+`open()` 固定 `/tmp` 路径是典型 setuid TOCTOU；用“可读普通文件 ↔ 目标权限文件符号链接”的高频切换竞争即可让高权限 open 读到受保护文件，注意程序固定 `write` 长度带来的 NUL padding。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze0-toctou-race`（OverTheWire Maze level 0，官方难度 5/10，内部 D4）。
- 程序：`/maze/maze0`，setuid `maze1`，i386 ELF，非 PIE，Canary，NX，带 debug info。
- 现象：路径 `/tmp/128ecf542a35ac5270a87dc740918404` 不存在；`/etc/maze_pass/maze1` 0400 仅 maze1 可读；直接运行无输出。

## 3. 适用条件

- 何时应该想到它：`objdump` 中出现 `access(...R_OK)` 后接 `setresuid/geteuid` 与 `open`；路径在可写目录且写死。
- 前提与成本：公开 wargame/授权靶场；能反复运行程序并捕获 stdout；可用 Python 多线程造竞争。

## 4. 操作步骤（可复现）

1. 静态分析确认调用顺序与路径；
2. 基线检查路径不存在、目标权限 0400、直接运行无输出；
3. 启动 2 个 racer 线程高频切换“0644 普通文件”和“symlink → /etc/maze_pass/maze1”；
4. 主循环执行 `/maze/maze0` 捕获 stdout，按 `split(b"\x00")[0].strip()` 清理 NUL padding，计算 SHA-256；
5. 用得到密码登录 maze1 验证；明文保存本地 gitignored `.private/`。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze0-toctou-race/`
- 脚本：`scripts/exploit_maze0.py`
- 结果：`FOUND_AT_TRY=247`、`secret_len=10`、`flag_sha256=fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`；登录 maze1 成功（uid=15001）。
- 局限：公开 wargame、单次自检；未做独立复验；不保存明文密码。

## 6. 失效条件与反例

- 不知道为何 stdout 有 19 字节：read 只读了 11 字节密码，但 write 固定写 0x13=19 字节，剩余是 memset 0；不截断 NUL 会算错哈希。
- 程序若使用 `O_NOFOLLOW` 或先 `fstat` 绑定的 fd，则 symlink 竞争失效。

## 7. 迁移与练习建议

- 可迁移题型：setuid 文件竞争、TOCTOU、符号链接攻击、Linux 权限提升教学题。
- 推荐练习：在本地授权自建 setuid 靶场复现；继续 Maze1+ 或尝试更精确的窗口控制。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze0）
