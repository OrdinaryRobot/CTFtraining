---
schema_version: 1
technique_id: "pwn/setuid-stack-overflow-fake-FILE-got-write"
name: "setuid 栈溢出后伪造 _IO_FILE 经 fprintf 任意写覆盖 GOT"
category: pwn
subcategory: "setuid/fsop-got"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；无 canary/无 PIE，栈可执行，GOT 可写（No RELRO）"
  - "溢出后可覆盖 FILE* 与参数指针，程序随后调用 fprintf/fwrite 等 stdio 函数"
  - "ASLR 关闭或可预测 libc/栈地址，可计算 _IO_file_jumps 与目标缓冲地址"
tools: ["objdump", "gdb", "gcc -m32", "python3", "sshpass"]
verified_on: "2026-12-22"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-pwn-maze6-exploit"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, stack-overflow, fsop, fake-FILE, got-overwrite, i386, overthewire, maze]
---

# 技巧：setuid 栈溢出后伪造 `_IO_FILE` 经 `fprintf` 任意写覆盖 GOT

## 1. 一句话说明

当栈溢出后程序直接 `exit()` 不返回（覆盖返回地址不可用）但会调用 `fprintf(fp, fmt, ...)` 时，可覆盖 `fp` 为栈上的伪造 `_IO_FILE`，设置 `_IO_write_ptr` 指向 GOT、`vtable` 为 libc `_IO_file_jumps`，让 `fprintf` 把输出当作“写入 FILE 缓冲区”落到 GOT（如 `exit@GOT`），再用 `exit@plt` 跳到栈上 shellcode。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 无 canary 栈溢出；后续有 `fprintf`/`fwrite` 等使用可被覆盖的 `FILE*`；GOT 可写（No/Partial RELRO）；主函数 `exit()` 不返回；常伴随 `memfrob` XOR 混淆 |
| 前提 | 公开授权 wargame/自建靶场；ASLR 关闭或可预测地址；能测得 `sizeof(FILE)=148`、字段偏移与 libc 基址 |
| 失效/不适用 | Full RELRO 只读 GOT、ASLR 开启无泄漏、glibc vtable 校验不允许伪造（需用合法 vtable，本例 `_IO_file_jumps` 合法）、输入不能含所需字节 |
| 常见误判 | 忽略 `memfrob`/XOR 等加密步骤（payload 需预编码且编码后不能含 NUL）；忘记 `_IO_USER_LOCK`/`_lock` 会导致锁访问崩溃；覆盖 GOT 后继续覆盖相邻 GOT 项需确认无后续调用依赖 |

## 3. 侦察与确认

1. `objdump` 看溢出长度、后续调用序列（`memfrob`、`fprintf`、`exit`）；
2. 确认保护：`checksec`（No canary/NX disabled/No RELRO）、`cat /proc/sys/kernel/randomize_va_space`；
3. 在目标同架构 libc 上测 `sizeof(FILE)` 与字段偏移（本机游戏服务器 gcc -m32 可编译测试）：`flags 0`、`write_base 16`、`write_ptr 20`、`write_end 24`、`lock 72`、`wide_data 88`、`mode 104`、`vtable_offset 70`、vtable at 148；
4. 取 libc32 基址与 `_IO_file_jumps` 符号偏移（本例 base `0xf7d6d000`, `_IO_file_jumps=0xf7fa27a8`）；
5. 用 gdb（`set exec-wrapper /usr/bin/env -i`）与固定 argv 长度测出 buffer 栈地址（本例 L=1024 时 `0xffffd914`）。

## 4. 步骤（最小可复现）

1. 构造目标字节 `raw`（长度 L，如 1024）：`raw[0:148]` 为 fake `_IO_FILE`：
   - `_flags = 0x8000`（`_IO_USER_LOCK`，低字节为 0 便于 `%s` 打印空 buf）；
   - `_IO_write_base = _IO_write_ptr = exit@GOT`，`_IO_write_end = exit@GOT+0x1000`；
   - `_lock = buf+0x380`（buffer 内清零区），`_wide_data=0`, `_mode=0`, `_vtable_offset=0`；
   - 偏移 148 存 `_IO_file_jumps`。
2. 溢出区：`raw+0x100 = buf`（fp）；`raw+0x110 = buf+0x120`（argv 指针）；`raw+0x124 = buf+0x140`；`raw+0x140 = shellcode 地址`；`raw+0x144 = 0`。
3. shellcode（`buf+0x180`）用 `int 0x80` open/read/write `/etc/maze_pass/mazeN+1`；raw 需满足不含 `0x2a`（因为 `argv[2] = raw ^ 0x2a` 且要无 NUL）；预编码后 `strcpy` 进入 buffer，`memfrob` XOR 0x2a 还原 raw。
4. `fprintf` 把 4 字节 shellcode 地址写入 `exit@GOT`（后续 `" : \n"` 写入相邻 GOT 项）；main 调 `exit@plt` 跳到 shellcode。

## 5. 验证方法

- 成功：输出受保护文件内容（本关 11 字节含换行，trim 后 10 字节），SHA-256 稳定且能登录 `maze7`（`uid=15007`）。
- 失败典型：`_IO_vfprintf` 崩溃（flags/lock/vtable 错）、无输出（地址不对/未命中）、`strlen` 截断（编码含 NUL）、`exit` 未跳转（GOT 偏移错）。
- 证据强度：OverTheWire Maze level 6 公开 wargame 实测（首次即通过；自检无独立验证员）。

## 6. 变体与边界

- 变体：覆盖 `strlen`/`fopen` 等 GOT 项；用 `_IO_str_jumps` 或 House of Apple 2 等广义 FSOP；输出字符串写多阶段地址；带 ASLR 时先泄露再写。
- 防护：Full RELRO、ASLR、canary、glibc vtable 校验加强、禁用可写 GOT；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-22
- 来源会话：`20261222-overthewire-pwn-maze6-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=d83b053c46aee54594debf5130bc476ebce3d24c27a4978c2ad7fb14d2ef6148`；登录 maze7 返回 `uid=15007(maze7)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-6/maze6`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261222-overthewire-maze6-fakefile-got`
- 相关技巧：`pwn/stack-8byte-shellcode-argv-loader`、`pwn/self-decrypting-stack-shellcode-argv-magic`
- 变更：2026-12-22 初稿（lead，OverTheWire Maze6）
