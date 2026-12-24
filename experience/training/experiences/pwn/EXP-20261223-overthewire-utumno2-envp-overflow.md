---
schema_version: 1
experience_id: "EXP-20261223-overthewire-utumno2-envp-overflow"
title: "OverTheWire Utumno2：argv[10]=envp[8] 越界读取与栈溢出复盘"
category: pwn
source_sessions:
  - "20261222-overthewire-pwn-utumno2-exploit"
technique_ids: ["pwn/setuid-stack-overflow-argv10-envp8"]
failure_ids: []
author: "lead"
created_at: "2026-12-23"
status: draft
confidence: medium
tags: [pwn, setuid, stack-overflow, argv, envp, shellcode, overthewire, utumno]
applicable_when: "程序在 argc/argv[0] 检查后越界读取 argv[k] 做 strcpy/拷贝到固定小栈 buffer，且可控 execve 环境时"
not_applicable_when: "有 canary/NX/ASLR 未绕过、无法控制 argv/env、或程序有边界检查时；未授权目标"
---

# 经验：OverTheWire Utumno2：argv[10]=envp[8] 越界读取与栈溢出复盘

## 1. 一句话结论

当 argc 检查阻止了多参数传递时，可利用 `argv[argc]=NULL` 后紧跟 `envp` 的布局：`argv[10]` 在 argc=1 时就是 `envp[8]`。把 124B 栈溢出 payload 放进第 9 个环境变量，覆盖 saved ret 到栈上 shellcode 即可绕过检查读取密码。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-pwn-utumno2-exploit`（OverTheWire Utumno level 2，overall difficulty 4/10，内部 D3）。
- 二进制：`/utumno/utumno2`，setuid `utumno3`，i386 ELF，No RELRO、无 canary、NX 开但 **stack executable**、non-PIE。
- 关键点：main 要求 argc==0 或 argc==1 且 argv[0][0]==0 才继续；随后 `strcpy(buf[12], argv[10])`；ASLR=0；gdb 测得 buf=0xffffdd5c。

## 3. 适用条件

- 何时应该想到它：看到 `argv` 常量偏移超过 argc 且缺乏边界检查；命令行参数被限制但环境变量仍可控；栈溢出无 canary。
- 前提与成本：授权 wargame；能编译/运行自定义 launcher（或 raw execve）；可测栈地址。

## 4. 操作步骤（可复现）

1. 计算布局：argv[0] 后 NULL、envp 紧随；`argv[10]=envp[8]`（argc=1）；
2. payload：`b"A"*16 + p32(buf+0x14) + shellcode(51B) + NOP pad 到 0x50 + "/etc/utumno_pass/utumno3"`；总长 124 与 gdb 测量时占位长度一致；
3. 用 C launcher `argv={"",0}`、`envp={"A0=1",...,payload,0}` 运行 `/utumno/utumno2`；
4. shellcode 用 `mov ebx,esp; add ebx,0x50` 定位路径（env 不能含 NUL，路径放末尾）；捕获输出，SHA-256 并登录 utumno3。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-pwn-utumno2-exploit/`
- 脚本：`scripts/exploit_utumno2.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=64b95445b16aa3f074c9e0c90625b363d0c35fa3674b4c617332dc5b9b4de14f`；登录 utumno3 `uid=16003(utumno3)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 若 env 被清空/受限，argv 越界读将得到不可控指针；若存在 canary/ASLR，需要额外泄漏或绕过。
- 首次 gcc 编译失败因 cwd 不可写（`Cannot create temporary file in ./`），需 `cwd="/tmp"`/`TMPDIR=/tmp`。

## 7. 迁移与练习建议

- 可迁移题型：argv/envp 布局、越界索引、栈溢出 shellcode、自定义 execve launcher。
- 推荐练习：继续 Utumno3+，练习有 canary/ASLR/NX 的场景。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-23 自检）
- 评审结论：draft
- 后续修订记录：2026-12-23 初稿（lead，OverTheWire Utumno2）
