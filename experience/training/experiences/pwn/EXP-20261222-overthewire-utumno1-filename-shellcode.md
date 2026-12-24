---
schema_version: 1
experience_id: "EXP-20261222-overthewire-utumno1-filename-shellcode"
title: "OverTheWire Utumno1：文件名 shellcode 加载器与 dirent 偏移复盘"
category: pwn
source_sessions:
  - "20261222-overthewire-pwn-utumno1-exploit"
technique_ids: ["pwn/setuid-filename-shellcode-mmap-loader"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [pwn, setuid, shellcode, mmap, filename, overthewire, utumno]
applicable_when: "程序从目录项文件名后缀复制数据到 RWX mmap 并跳转执行，且文件名有字符限制时"
not_applicable_when: "W^X/禁止 mmap 可执行、文件名长度/字符限制导致无法编码 shellcode 与路径、或偏移校验无法满足时"
---

# 经验：OverTheWire Utumno1：文件名 shellcode 加载器与 dirent 偏移复盘

## 1. 一句话结论

遇到 `opendir/readdir` 把文件名后缀复制到 RWX mmap 并改写返回地址的题，可把 shellcode 编码进文件名（前缀 `sh_`）；注意 `d_name` 本身就在 `struct dirent` 偏移 0xb，代码比较的是 `d_name[0:3]`，别多写前缀；文件名不能含 `/` 或 NUL，需用占位字符编码并在 shellcode 中运行时替换成 `/`。

## 2. 来源与情境

- 来源会话：`20261222-overthewire-pwn-utumno1-exploit`（OverTheWire Utumno level 1，overall difficulty 4/10，内部 D3）。
- 二进制：`/utumno/utumno1`，setuid `utumno2`，i386 ELF，No RELRO、canary、NX、stack exec、non-PIE。
- 关键点：main mmap RWX；`readdir` 检查 `d_name` 前 3 字节 `sh_`；匹配则 `run(d_name+3)`；`run` 把后缀 `strncpy` 到 mmap 并把 mmap 地址写入 `[ebp+4]` 返回地址。

## 3. 适用条件

- 何时应该想到它：程序将目录项/文件名内容复制到可执行映射并跳转；或输入内容来自文件名。
- 前提与成本：授权 wargame；能创建长文件名；能汇编 no-NUL/no-`/` shellcode 并编码路径。

## 4. 操作步骤（可复现）

1. 构造 shellcode：从 `[0x804b24c]` 读 mmap 指针，`+0x60` 指向编码路径；循环替换 `|`→`/`（`mov dl,0x30; dec dl`）；open/read/write `/etc/utumno_pass/utumno2`；
2. 文件名 = `sh_` + shellcode(82B) + NOP pad 到 0x60 + `|etc|utumno_pass|utumno2`；
3. 运行 `/utumno/utumno1 <dir>`；首次若输出为空，用 gdb 在循环体看 `d_name` 字节确认偏移；
4. 捕获输出、SHA-256，登录 utumno2 验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-overthewire-pwn-utumno1-exploit/`
- 脚本：`scripts/exploit_utumno1.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=8380e8bbcf5c8f747438e62bf69434a9af8bcf35e0e22d642be768016572eedd`；登录 utumno2 `uid=16002(utumno2)`、`LOGIN_OK`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 首次用 `A*11 + sh_` 前缀失败：`d_name` 在 dirent 偏移 0xb 处开始，`entry+0xb` 即 d_name[0]，多写 11 字节使检查不匹配并且后缀错位。
- 若 shellcode 机器码包含 `0x2f` 或 `0x00`，无法作为文件名创建；需改写指令或用编码（如 `mov dl,0x30; dec dl` 生成 `0x2f`）。

## 7. 迁移与练习建议

- 可迁移题型：文件名/环境变量/路径数据驱动的 shellcode 加载、mmap 执行。
- 推荐练习：继续 Utumno2+。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，OverTheWire Utumno1）
