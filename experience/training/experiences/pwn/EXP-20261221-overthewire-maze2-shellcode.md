---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze2-shellcode"
title: "OverTheWire Maze2：8 字节栈 shellcode 限制与 argv[0] 长 shellcode 跳板"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze2-analysis"
technique_ids: ["pwn/stack-8byte-shellcode-argv-loader"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, shellcode, stack-exec, i386, overthewire, maze]
applicable_when: "程序把少量可控字节复制到可执行栈并 call，且调用现场栈上有指向 argv/可控长数据的指针时"
not_applicable_when: "NX/CET 阻塞栈执行、argv 不可控、shellcode 无法避免 NUL 字节且无编码方案时"
---

# 经验：OverTheWire Maze2：8 字节栈 shellcode 限制与 argv[0] 长 shellcode 跳板

## 1. 一句话结论

只有 8 字节栈 shellcode 空间时，不必在这 8 字节内完成全部逻辑：利用 `call` 时刻 `[esp+4]` 保存的 `argv` 指针，6 字节 loader `mov eax,[esp+4]; jmp [eax]` 直接跳到 `argv[0]` 中的长 shellcode；`argv[1]` 剩余字节可存路径数据。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze2-analysis`（OverTheWire Maze level 2，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze2`，setuid `maze3`，i386 ELF，non-PIE，栈可执行；`argc==2`，`strncpy(buf, argv[1], 8); call buf`。
- 栈帧：`[ebp-0x14]=argv`；`[ebp-0x10]=&buf`；buf 在 `[ebp-0xc]`；调用前 `esp` 到 `call` 后 `[esp+4]` 正好是 `argv`。

## 3. 适用条件

- 何时应该想到它：看到极小栈 shellcode 空间且栈可执行；检查 `call` 时的寄存器/栈保存值。
- 前提与成本：授权 wargame；能控制 `argv[0]`（`os.execve` bytes）；shellcode 无 NUL。

## 4. 操作步骤（可复现）

1. 静态分析 main 栈布局与 `call buf` 时 `[esp+4]`；
2. `LOADER = 8b 44 24 04 ff 20 90 90`；
3. `argv[1] = LOADER + b"/etc/maze_pass/maze3"`；
4. `argv[0]` 放 null-free open/read/write shellcode；`os.execve("/maze/maze2", [SHELLCODE, LOADER+path], os.environ)`；
5. 捕获 stdout（11 字节：10 字节密码+换行），trim 后 SHA-256，登录 maze3 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze2-analysis/`
- 脚本：`scripts/exploit_maze2.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`；登录 maze3 `uid=15003(maze3)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- NX 开启时栈不可执行，需转 ROP/SROP；
- `argv[0]` 不可控或含 NUL 时需改用 env/文件内容或其他指针；
- 若调用现场 `[esp+4]` 不是 argv（编译器栈布局变化），loader 偏移需要重新计算。

## 7. 迁移与练习建议

- 可迁移题型：短栈 shellcode、栈可执行、argv/env 指针跳板、i386/amd64 shellcode 编码。
- 推荐练习：继续 Maze3+；练习 NX 下的 ROP/SROP 与 null-free 编码。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze2）
