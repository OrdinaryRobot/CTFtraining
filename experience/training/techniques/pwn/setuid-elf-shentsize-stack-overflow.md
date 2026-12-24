---
schema_version: 1
technique_id: "pwn/setuid-elf-shentsize-stack-overflow"
name: "ELF 解析器可控 e_shentsize 导致栈溢出与多份 payload 对齐"
category: pwn
subcategory: "setuid/stack-overflow-elf-parser"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；无 canary/无 PIE/栈可执行"
  - "程序从用户文件读取 ELF 头并把 e_shentsize/e_shnum 等字段当 read 长度/循环上界"
  - "ASLR 关闭或可预测栈/libc 地址"
tools: ["objdump", "gdb", "python3", "sshpass"]
verified_on: "2026-12-22"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-pwn-maze7-exploit"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, elf, stack-overflow, shellcode, i386, overthewire, maze]
---

# 技巧：ELF 解析器可控 e_shentsize 导致栈溢出与多份 payload 对齐

## 1. 一句话说明

当程序用文件内可控字段作为 `read()` 长度（如 ELF `e_shentsize`）读入固定栈 buffer 时，放大该字段即可栈溢出；注意 `e_shnum` 循环上界常带 `<=`（多读一次），需在文件对应偏移准备多份 payload；用 ASLR=0/gdb 测得栈地址后覆盖 saved return 指向栈上 shellcode。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 解析 ELF/协议字段的 setuid 程序；`read(fd, stack_buf, file_controlled_len)`；无栈保护/可执行栈 |
| 前提 | 公开授权 wargame；可控输入文件；ASLR 关闭或已泄漏地址；能布置循环前置解析所需字段 |
| 失效/不适用 | 有 canary/NX/ASLR 未泄漏；read 长度被 clamp；路径/权限不允许提供文件 |
| 常见误判 | 忽略循环 `jle` 会读两次（`e_shnum=1` 读 0 和 1），只放一份 payload 会被第二次读覆盖/截断；忽略 heap 预读阶段需要的 sh_offset/sh_size 合法性 |

## 3. 侦察与确认

1. `objdump` 看 `read` 长度来源与栈 buffer 到 saved ret 的偏移；
2. 确认 `checksec`（No canary、NX disabled/stack exec）与 `randomize_va_space`；
3. 确认循环边界（`<=` 还是 `<`）和每次 read 的文件偏移推进；
4. gdb 在循环开始处断下，用固定 argv/env（`set exec-wrapper /usr/bin/env -i`）测 buffer 绝对地址。

## 4. 步骤（最小可复现）

1. 构造 ELF 头：`e_shoff` 指向 payload 区，`e_shentsize=E`（如 0x200），`e_shnum=1`，`e_shstrndx=0`；
2. 文件在 `e_shoff` 和 `e_shoff+E` 各放一份 payload；payload 开头放合法 `sh_offset`(+0x10) 与 `sh_size`(+0x14) 供前置 lseek/read 使用（可指向文件内 "PWN\0" 字符串）；
3. payload 偏移到 saved ret（本例 buffer+0x40；saved ebx 0x38、ebp 0x3c）写 `buf_addr + shellcode_offset`；
4. shellcode 用 `int 0x80` open/read/write `/etc/maze_pass/mazeNX`；
5. 在游戏服务器运行 `/maze/maze7 /tmp/mz7elf` 并捕获输出、SHA-256、登录下一关验证。

## 5. 验证方法

- 成功：输出受保护文件内容（本例 11 字节含换行，trim 后 10 字节），SHA-256 稳定且能登录 `maze8`（`uid=15008`）。
- 失败典型：只输出/崩溃一次（第二次 read 覆盖）、`free()` 崩溃（heap 字段非法）、ret 地址不对。
- 证据强度：OverTheWire Maze level 7 公开 wargame 实测（一次成功；自检无独立验证员）。

## 6. 变体与边界

- 变体：其它解析器（图片/网络包/压缩格式）的可控长度字段；循环边界 `<=` 与偏移对齐；用 `jmp esp` 替代绝对栈地址。
- 防护：canary、NX、ASLR、长度校验、只读路径；
- 合规：仅用于公开授权 wargame/自建靶场。

## 7. 证据

- `verified_on`：2026-12-22
- 来源会话：`20261222-overthewire-pwn-maze7-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=4df5d4057204cf3c9e358abb20f9aa19909be3bf4a4473aa4bbf8bb4b26bef30`；登录 maze8 返回 `uid=15008(maze8)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-7/maze7`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261222-overthewire-maze7-shentsize`
- 相关技巧：`pwn/setuid-stack-overflow-fake-FILE-got-write`
- 变更：2026-12-22 初稿（lead，OverTheWire Maze7）
