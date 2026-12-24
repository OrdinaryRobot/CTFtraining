---
schema_version: 1
technique_id: "pwn/tiny-elf-file-check-exec-bypass"
name: "通过文件头/段表校验的极小 ELF 构造与 execv 利用"
category: pwn
subcategory: "setuid/custom-elf-exec"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；setuid 程序会校验并 execv 用户提供的文件"
  - "校验字段可满足（如 e_ident 字节乘积与 p_paddr 相等）且文件大小上限允许极小 ELF"
  - "执行器允许文件可执行、cwd/路径可控"
tools: ["objdump", "readelf", "python3", "paramiko"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-overthewire-pwn-maze4-analysis"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, elf, shellcode, i386, file-check, overthewire, maze]
---

# 技巧：通过文件头/段表校验的极小 ELF 构造与 execv 利用

## 1. 一句话说明

当 setuid 程序读取待执行文件的 ELF 头与首个 program header 做简单一致性校验后 `execv(argv[1], NULL)` 时，可以手写一个 ≤123 字节的 ELF32：让 `e_ident[EI_OSABI] * e_ident[EI_ABIVERSION] == p_paddr`（都设 0），只保留一个自映射 PT_LOAD，入口放 `setreuid(target_uid,target_uid)` + `execve("//bin//sh")` shellcode。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | setuid 程序读取文件前 52B/32B Phdr 并做字段校验，然后 `execv(argv[1], ...)`；文件大小限制在百字节级 |
| 前提 | 授权公开 wargame/自建靶场；内核允许极小 ELF（无节表、PT_LOAD 自映射）；可利用 euid 保持/提权到目标 uid |
| 失效/不适用 | 校验 ELF magic/架构/段标志更严格、要求签名/哈希、禁止执行用户文件、exec 重置权限 |
| 常见误判 | 忽略 `execv(argv[1], NULL)` 传 NULL argv 仍可执行；忘记在 shellcode 前 `setreuid(15005,15005)` 防止 shell 丢权限；p_paddr 与 e_ident 字节乘积不等导致校验失败 |

## 3. 侦察与确认

1. `objdump -d -M intel --disassemble=main` 看文件读取、`lseek(e_phoff)`、`read(32)`、比较的偏移与常量；
2. `readelf -l` 确认段偏移/字段：`[phdr+0x0c] = p_paddr`，`elf_hdr[7]=EI_OSABI`，`elf_hdr[8]=EI_ABIVERSION`；
3. 计算文件大小上限（如 `cmp eax,0x7b; jg fail` → ≤123 字节）；
4. 验证目标 uid（如 maze5 uid=15005）与 euid 关系。

## 4. 步骤（最小可复现）

1. 用 Python struct 构造 ELF32：
   - `e_ident = b"\x7fELF" + [1,1,1,0,0,0,0,0,0,0,0,0]`
   - `e_phoff=52`, `e_entry=0x08048000+84`, `e_phnum=1`
   - `p_type=1`, `p_offset=0`, `p_vaddr=0x08048000`, `p_paddr=0`, `p_filesz=p_memsz=122`, `p_flags=7`, `p_align=0x1000`
2. 38 字节 shellcode：`setreuid(15005,15005)`（syscall 70=0x46）后 push `//sh`/`/bin` 构造 `execve("//bin//sh", ...)`。
3. 上传到游戏服务器可写目录并 chmod +x；运行 `/maze/maze4 /tmp/maze4work/tiny`，stdin 喂 `cat /etc/maze_pass/maze5; exit`。
4. 捕获 stdout，trim 后 SHA-256，登录下一关验证。

## 5. 验证方法

- 成功：输出 10 字节密码（11 字节含换行），SHA-256 稳定，能登录 `maze5`（`uid=15005`）。
- 失败典型：`file not executed`（校验未过）、`open`/`stat` 失败、Exec format error（ELF 字段不完整）、shell 掉权（缺 setreuid）。
- 证据强度：OverTheWire Maze level 4 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：调整 `e_ident[7]*e_ident[8]` 匹配非零 p_paddr；使用 ELF64；shellcode 直接用 syscall 读密码而不 exec shell；用 memfd/脚本等替代 ELF。
- 防护：校验 magic/机器/段数量/哈希签名；exec 时降权；禁止执行用户可写文件；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-21
- 来源会话：`20261221-overthewire-pwn-maze4-analysis`
- 关键数据：tiny ELF 122 字节（entry 0x8048054，38B code）；`secret_len=10`；`flag_sha256=ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`；登录 maze5 `uid=15005(maze5)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-4/maze4`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-overthewire-maze4-tinyelf`
- 相关技巧：`pwn/self-decrypting-stack-shellcode-argv-magic`、`pwn/stack-8byte-shellcode-argv-loader`
- 变更：2026-12-21 初稿（lead，OverTheWire Maze4）
