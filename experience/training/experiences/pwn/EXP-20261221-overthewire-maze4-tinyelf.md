---
schema_version: 1
experience_id: "EXP-20261221-overthewire-maze4-tinyelf"
title: "OverTheWire Maze4：通过 ELF 头/段表校验的极小 ELF 构造复盘"
category: pwn
source_sessions:
  - "20261221-overthewire-pwn-maze4-analysis"
technique_ids: ["pwn/tiny-elf-file-check-exec-bypass"]
failure_ids: []
author: "lead"
created_at: "2026-12-21"
status: draft
confidence: medium
tags: [pwn, setuid, elf, shellcode, overthewire, maze]
applicable_when: "setuid 程序校验用户提交文件的 ELF 头/Phdr 字段后 execv 执行时"
not_applicable_when: "目标要求更严格签名/哈希/magic 校验或禁止执行用户文件；未授权目标"
---

# 经验：OverTheWire Maze4：通过 ELF 头/段表校验的极小 ELF 构造复盘

## 1. 一句话结论

maze4 检查 `p_paddr == elf_hdr[7]*elf_hdr[8]` 且文件 ≤123 字节后 `execv(argv[1], NULL)`；手写 122 字节 ELF32（两字节置 0、p_paddr=0、单 PT_LOAD 自映射）并在入口放 `setreuid(15005,15005)+execve("//bin//sh")` 即可拿 shell 读密码。

## 2. 来源与情境

- 来源会话：`20261221-overthewire-pwn-maze4-analysis`（OverTheWire Maze level 4，官方 5/10，内部 D4）。
- 二进制：`/maze/maze4`，setuid `maze5`，i386 ELF，Canary，NX，non-PIE。
- 关键逻辑：读 argv[1] 前 52B 与首个 Phdr；比较 `phdr+0x0c(p_paddr)` 与 `elf[7]*elf[8]`；`st_size<=0x7b`；通过后 `puts("valid file, executing"); execv(argv[1], NULL)`。

## 3. 适用条件

- 何时应该想到它：setuid 程序读取文件头/段表并 execv 用户提供的文件；校验只依赖少量字段。
- 前提与成本：授权公开靶场；可用 Python struct 构造 ELF；可上传可执行文件；目标 uid 已知（maze5=15005）。

## 4. 操作步骤（可复现）

1. 读取反汇编确定校验字段与大小上限；
2. 构造 122 字节 ELF32：`e_ident[7]=e_ident[8]=0`、`e_phoff=52`、`e_entry=0x8048054`、单 PT_LOAD RWX、`p_paddr=0`；
3. 尾部 38 字节 shellcode：`setreuid(15005,15005)` 后 `execve("//bin//sh", ["//bin//sh",NULL], NULL)`；
4. 上传到 `/tmp/maze4work/tiny`，运行 `/maze/maze4 /tmp/maze4work/tiny`，stdin 输入 `cat /etc/maze_pass/maze5; exit`；
5. 输出 trim 后计算 SHA-256，并登录 maze5 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261221-overthewire-pwn-maze4-analysis/`
- 脚本：`scripts/build_tiny_elf.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：122 字节 ELF、entry 0x8048054、secret_len=10、`flag_sha256=ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`；登录 maze5 `uid=15005(maze5)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 若校验 ELF magic、PT_LOAD 权限、段数量或哈希签名，则需扩展 ELF 结构；
- 若 exec 后清空 euid 或禁止执行用户可写文件，需改其他路线；
- `execv` 第二参数为 NULL 在 Linux 上可执行当前 ELF，但某些内核/平台可能拒绝。

## 7. 迁移与练习建议

- 可迁移题型：setuid 文件校验绕过、极小 ELF/ELF 伪造、shellcode + execve。
- 推荐练习：继续 Maze5+；练习 ELF64、更多段表和权限保持。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-21 自检）
- 评审结论：draft
- 后续修订记录：2026-12-21 初稿（lead，OverTheWire Maze4）
