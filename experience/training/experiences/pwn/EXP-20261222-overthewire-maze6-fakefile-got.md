---
schema_version: 1
experience_id: "EXP-20261222-overthewire-maze6-fakefile-got"
title: "OverTheWire Maze6：栈溢出后用 fake _IO_FILE 任意写覆盖 exit@GOT 复盘"
category: pwn
source_sessions:
  - "20261222-overthewire-pwn-maze6-exploit"
technique_ids: ["pwn/setuid-stack-overflow-fake-FILE-got-write"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [pwn, setuid, stack-overflow, fsop, fake-FILE, got-overwrite, overthewire, maze]
applicable_when: "无 canary/无 PIE/ASLR 关闭且溢出后会调用 fprintf/FILE* 的 setuid 题，而 main 以 exit 结束无法用返回地址"
not_applicable_when: "Full RELRO、ASLR 开启无法预测地址、vtable 校验阻止伪造 FILE、或没有可控 FILE* 参数时"
---

# 经验：OverTheWire Maze6：栈溢出后用 fake `_IO_FILE` 任意写覆盖 exit@GOT 复盘

## 1. 一句话结论

溢出后若程序调 `exit()` 不返回，可覆盖 `fp` 为栈上伪造的 `_IO_FILE`，令 `fprintf` 把输出直接 memcpy 到 `_IO_write_ptr`（指向 `exit@GOT`），将栈上 shellcode 地址写入 GOT，随后 `exit@plt` 跳转 shellcode；注意 `memfrob` XOR 42 要预编码且避免 NUL。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-pwn-maze6-exploit`（OverTheWire Maze level 6，官方难度 5/10，内部 D4）。
- 二进制：`/maze/maze6`，setuid `maze7`，i386 ELF，无 canary，NX disabled/stack executable，No RELRO，non-PIE。
- 环境：游戏服务器 `randomize_va_space=0`；libc32 基址 `0xf7d6d000`，`_IO_file_jumps=0xf7fa27a8`；`sizeof(FILE)=148`；gdb 测得 L=1024 空环境下 buf=`0xffffd914`。

## 3. 适用条件

- 何时应该想到它：栈溢出存在但 `main` 以 `exit()` 结束；程序随后调用 `fprintf(fp, fixed_fmt, ...)`，`fp` 与参数指针都可被溢出覆盖。
- 前提与成本：授权 wargame；ASLR 关闭/可预测；需测 FILE 布局与 libc 符号偏移（游戏服务器有 gcc/gdb 可辅助）。

## 4. 操作步骤（可复现）

1. 确认溢出偏移：buf 到 `fp` 0x100、argv 指针 0x110；
2. 伪造 `_IO_FILE`（`_flags=0x8000`, `_IO_write_base/ptr=exit@GOT`, `_IO_write_end=exit@GOT+0x1000`, `_lock` 指向 buffer 零区, vtable=`_IO_file_jumps`）；
3. 伪造 argv 指针指向 fake argv，使 `argv[1]` 指向 4 字节 shellcode 地址字符串；
4. 将期望栈字节 `raw` 预先 XOR 0x2a 作为 `argv[2]`（因 `memfrob` 会 XOR 42 还原），确保编码后无 NUL；
5. 运行 `/maze/maze6 /tmp/mz6out <encoded>`，shellcode 读取 `/etc/maze_pass/maze7`，验证登录。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-pwn-maze6-exploit/`
- 脚本：`scripts/exploit_maze6.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=d83b053c46aee54594debf5130bc476ebce3d24c27a4978c2ad7fb14d2ef6148`；登录 maze7 `uid=15007(maze7)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 若 `checksec` 显示 Full RELRO（GOT 只读）或 vtable 校验失败，则不能走此路线；
- 若 ASLR 开启，需要先泄漏 libc/栈地址；
- 若把输入直接作为 argv 字符串但包含 NUL，`strcpy` 截断；必须用 XOR 编码并检查无 0x00。

## 7. 迁移与练习建议

- 可迁移题型：setuid 栈溢出 + FSOP、GOT 覆写、带 XOR 混淆的溢出。
- 推荐练习：继续 Maze7+；尝试 ASLR 下的泄漏 + 二次利用。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，OverTheWire Maze6）
