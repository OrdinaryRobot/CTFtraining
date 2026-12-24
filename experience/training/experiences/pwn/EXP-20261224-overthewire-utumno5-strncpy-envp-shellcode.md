---
schema_version: 1
experience_id: "EXP-20261224-overthewire-utumno5-strncpy-envp-shellcode"
title: "OverTheWire Utumno5：argv[10]=envp[8] + strncpy 20B 覆盖返回地址到 env 内 shellcode"
category: pwn
source_sessions:
  - "20261224-overthewire-pwn-utumno5-exploit"
technique_ids: ["pwn/setuid-argv10-envp8-strncpy-ret2env-shellcode"]
failure_ids: []
author: "lead"
created_at: "2026-12-24"
status: draft
confidence: medium
tags: [pwn, setuid, stack-overflow, argv, envp, strncpy, shellcode, overthewire, utumno]
applicable_when: "程序在 argc==1 且 argv[0] 空串时访问 argv[10] (=envp[8])，并把该字符串 copy/strncpy 进小栈缓冲区，且 env 字符串在栈上可执行"
not_applicable_when: "ASLR 开启且无栈泄漏、env 被清理/过滤 NUL、栈 NX 且无 ROP、或 argv[10] 不是 envp[8] 的布局时；未授权目标"
---

# 经验：OverTheWire Utumno5：argv[10]=envp[8] + strncpy 20B 覆盖返回地址到 env 内 shellcode

## 1. 一句话结论

`argc==1 && argv[0]==""` 时 `argv[10]` 即 `envp[8]`；`hihi` 对长度 >19 的字符串执行 `strncpy(buf[12], p, 20)`，刚好写入 20 字节覆盖 saved ret 为 `envp[8]+20`，把无 NUL shellcode 放在 env 字符串后半段即可执行；注意被劫持函数返回时 eax 不一定是 0、payload 长度变化会移动 env 地址。

## 2. 来源与情境

- 来源会话：`20261224-overthewire-pwn-utumno5-exploit`（OverTheWire Utumno level 5，内部 D3）。
- 二进制：`/utumno/utumno5`，setuid `utumno6`，i386 ELF，non-PIE、无 canary、栈 RWE、ASLR=0。
- 关键点：main 允许 `argc==1 && argv[0][0]==0`；对 `argv[10]` 调 `hihi`；hihi 长度 >19 用 `strncpy(...,20)`，否则 `strcpy` 溢出 12 字节 buffer。

## 3. 适用条件

- 何时应该想到它：需要绕过 argv 参数数量限制但环境变量可控；`argv[10]` 越界读落到 envp[8]；固定长度拷贝刚好覆盖 ret；栈可执行且 ASLR=0/可测。
- 前提与成本：授权 wargame；能构造 `argv={"",0}` 和 9 个 env（最后一个是 payload）的 launcher；能 gdb 跟踪 exec 测 env 地址。

## 4. 操作步骤（可复现）

1. 写 C launcher：`argv={"",0}`，`envp={"A0=1".."A7=1",payload,0}`，`execve(target,argv,envp)`。
2. 用 gdb `set follow-exec-mode same`、break `hihi` 测 `envp[8]`、`ebp`、`buf`；确认 `ret` 在 buffer+16。
3. payload：`b"A"*16 + p32(envp8+20) + shellcode`；长度需 >20；envp8+20 指向未进入 hihi 栈帧的 shellcode 部分。
4. shellcode 需无 NUL（env 限制）：`xor eax,eax; mov al,0x46; ... setreuid(uid,uid)` 用 `xor reg; mov reg16` 规避 0 字节；再 `execve("/bin/sh", ["/bin/sh",NULL], NULL)`。
5. 若修改 shellcode 长度，环境字符串总长改变会移动初始栈上 envp[8] 地址，必须重测；延迟发送 shell 命令（或 launcher 直接继承 stdin）。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261224-overthewire-pwn-utumno5-exploit/`
- 脚本：`scripts/exploit_utumno5.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`envp[8]=0xffffdfb0`、`sc=0xffffdfc4`、`secret_len=10`、`flag_sha256=0eca3a238fd4b2b75c8309aec1b7c7bac85452a86a47ea4151315ec711a241ad`；登录 utumno6 `uid=16006`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 第一次真实利用失败：hihi 调用 strncpy 后 eax 保留返回指针，shellcode 只用 `mov al,0x46` 无法得到 syscall 70，setreuid 失败，shell 降权到 utumno5，读取 utumno6 报 Permission denied。加 `xor eax,eax` 后成功。
- payload 从 53B 增加到 55B 后，envp[8] 从 0xffffdfb2 移到 0xffffdfb0；不重测会跳到错误地址。
- 若 argv[0] 非空或 argc!=1，`argv[10]` 不指向 envp[8]；hihi 长度 ≤19 分支是 strcpy（也会溢出但带 NUL，覆盖 ret 方式不同）。

## 7. 迁移与练习建议

- 可迁移题型：argv/envp 布局滥用、固定长度 strncpy 覆盖返回地址、env 字符串内 shellcode。
- 推荐练习：Utumno6+；练习 ASLR/NX 下泄漏与 ROP。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-24 自检）
- 评审结论：draft
- 后续修订记录：2026-12-24 初稿（lead，OverTheWire Utumno5）
