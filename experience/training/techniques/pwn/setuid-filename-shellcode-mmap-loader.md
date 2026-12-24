---
schema_version: 1
technique_id: "pwn/setuid-filename-shellcode-mmap-loader"
name: "目录项文件名后缀加载 shellcode 到 RWX mmap（文件名不能含 / 与 NUL）"
category: pwn
subcategory: "setuid/filename-shellcode"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；可创建目录和长文件名"
  - "程序遍历目录项并把 d_name 后缀复制到可执行 mmap 并跳到该地址"
  - "能构造不含 '/' 与 NUL 的 shellcode/编码路径"
tools: ["objdump", "gdb", "python3", "pwntools(as)", "sshpass"]
verified_on: "2026-12-22"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-pwn-utumno1-exploit"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [pwn, setuid, shellcode, mmap, filename, i386, overthewire, utumno]
---

# 技巧：目录项文件名后缀加载 shellcode 到 RWX mmap（文件名不能含 / 与 NUL）

## 1. 一句话说明

程序遍历 `opendir/readdir` 的目录项，对满足前缀的文件名把后缀复制到 `mmap(PROT_READ|WRITE|EXEC)` 页面并跳转执行时，可以把 shellcode 直接编码进文件名；但文件名不能含 `/` 与 NUL，需要把路径用替代字符（如 `|`）编码并在 shellcode 运行时替换为 `/`，同时确保 shellcode 机器码本身不含 `/`（0x2f）或 NUL。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | `mmap(..., 7, ...)` RWX；`opendir/readdir`；对 `dirent->d_name` 做 `strncmp` 后 `strncpy` 到 mmap；函数返回地址被改到 mmap 地址 |
| 前提 | 公开授权 wargame/自建靶场；能创建目录/文件名；文件名长度 ≤255；可构造 null/slash-free shellcode |
| 失效/不适用 | 文件名过滤 '/'（不可避免的路径需编码替代）；mmap 不可执行；`strncmp` 偏移/前缀与预期不符；NX/CET 阻止跳转 |
| 常见误判 | 把 `struct dirent` 的 `d_name` 偏移（i386 常为 0xb）误当额外前缀；`strncmp(entry+0xb, "sh_", 3)` 比较的是 d_name 开头而非 d_name+11；shellcode 字节恰好出现 0x2f（`/`）或 0x00 导致文件名非法/截断 |

## 3. 侦察与确认

1. `objdump` 看 mmap 标志（PROT=7 / MAP_ANON）、readdir 检查的字符串与偏移、run 如何写 saved ret；
2. 在目标同架构环境检查 `offsetof(struct dirent, d_name)`（i386 常见 11）；
3. 用 `strace -f` 看 `getdents64` 与系统调用；用 gdb 在循环体看 `d_name` 原始字节确认偏移；
4. 用 pwntools/keystone 汇编 shellcode 并断言 `b"\x00" not in sc and b"/" not in sc`。

## 4. 步骤（最小可复现）

1. 构造 shellcode（如 82B）：从全局读 mmap 指针 → 加路径偏移 0x60 → 循环把 `|`(0x7c) 替换为 `/`（用 `mov dl,0x30; dec dl` 避免 0x2f 立即数）→ open/read/write 密码文件；
2. 文件名 = `b"sh_" + shellcode + b"\x90"*(0x60-len(sc)) + b"|etc|utumno_pass|utumno2"`（不能含 `/`、NUL，长度≤255）；
3. 在 `/tmp` 创建目录和该文件名；运行 `/utumno/utumno1 /tmp/<dir>`；
4. 捕获 stdout、strip、计算 SHA-256，登录下一关验证。

## 5. 验证方法

- 成功：程序输出受保护文件内容（本例 11 字节含换行，strip 后 10 字节），哈希稳定且能登录 `utumno2`（`uid=16002`）。
- 失败典型：输出为空（文件名检查未命中/偏移理解错）、SIGSEGV（跳转地址错）、无文件读（路径编码或偏移错）。
- 证据强度：OverTheWire Utumno level 1 公开 wargame 实测（修正偏移后一次成功；自检无独立验证员）。

## 6. 变体与边界

- 变体：用 mmap 指针全局/寄存器定位；将路径编码为其他占位字符；文件名长度不足时把 shellcode 放多文件交互；PIE 时在 shellcode 内自定位。
- 防护：禁止 RWX mmap、严格校验文件名/长度、W^X、CNRY/ASLR；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-22
- 来源会话：`20261222-overthewire-pwn-utumno1-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=8380e8bbcf5c8f747438e62bf69434a9af8bcf35e0e22d642be768016572eedd`；登录 utumno2 返回 `uid=16002(utumno2)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-utumno-1/utumno1`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261222-overthewire-utumno1-filename-shellcode`
- 相关技巧：`misc/execute-only-binary-memory-dump-ld-preload`
- 变更：2026-12-22 初稿（lead，OverTheWire Utumno1）
