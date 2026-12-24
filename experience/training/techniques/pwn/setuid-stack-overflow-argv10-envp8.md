---
schema_version: 1
technique_id: "pwn/setuid-stack-overflow-argv10-envp8"
name: "argv 越界读取落到 envp（argv[10]=envp[8]）的栈溢出利用"
category: pwn
subcategory: "setuid/stack-overflow-envp"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；可控制 execve 的 argv 与环境变量"
  - "程序存在 argc/argv[0] 特殊检查后对 argv[越界索引] 做 strcpy 到固定栈 buffer"
  - "无 canary/ASLR 关闭或可测栈地址；栈可执行或可用 ROP"
tools: ["objdump", "gdb", "gcc -m32", "python3", "sshpass"]
verified_on: "2026-12-23"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-pwn-utumno2-exploit"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [pwn, setuid, stack-overflow, argv, envp, shellcode, i386, overthewire, utumno]
---

# 技巧：argv 越界读取落到 envp（argv[10]=envp[8]）的栈溢出利用

## 1. 一句话说明

Linux 进程初始栈中 `argv` 数组以 NULL 结尾，紧接着是 `envp` 数组。如果程序在特殊条件下读取 `argv[k]`（如 argc=1 时读取 `argv[10]`），它实际拿到的是 `envp[8]`；因此可以把溢出 payload 放进第 9 个环境变量，绕过命令行参数限制触发栈溢出。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 程序读取 `argv[N]` 但 N 大于正常 argc 且没有边界检查；`argc==0` 或 `argc==1 && argv[0][0]==0` 等可绕过的前置检查；`strcpy` 到小栈 buffer |
| 前提 | 公开授权 wargame/自建靶场；能构造 `argv`（如 C launcher 或 raw execve）；无 canary/ASLR 可测或栈可执行 |
| 失效/不适用 | 环境变量被过滤/清空、argv/env 布局不同（如 execve 空 argv 被禁止）、有 canary/NX/ASLR 未绕过 |
| 常见误判 | 以为 argv[1..] 只能通过命令行参数控制（argc 检查拒绝多参数时）；忘记 `argv[argc] = NULL`，因此 `argv[argc+1+i] = envp[i]`；env 字符串不能含 NUL，shellcode 需 null-free |

## 3. 侦察与确认

1. 反汇编 main，看 argc/argv[0] 分支与 `strcpy` 源参数（如 `[ebp+0xc]+0x28` = `argv[10]`）和 buffer 大小；
2. 计算偏移：`buf` 在 `ebp-0xc` → saved ret 在 buffer+0x10；
3. 确认环境：`checksec`（无 canary、栈 exec）、`cat /proc/sys/kernel/randomize_va_space`；
4. 用 C launcher/gdb（`catch exec` + `b *main_after_strcpy`）测出 buffer 绝对地址；payload 长度与 env 字符串长度固定后地址稳定。

## 4. 步骤（最小可复现）

1. payload 布局：`16B padding + p32(buf+0x14) + shellcode + NOP pad 到 0x50 + path`；
2. shellcode 用 `mov ebx,esp; add ebx,0x50` 定位路径（避免绝对地址），`int 0x80` open/read/write 目标密码文件；确保 machine code 无 NUL；
3. C launcher：
   ```c
   char *argv[] = {"", 0};
   char *envp[] = {"A0=1",...,"A7=1",payload,0};
   execve("/utumno/utumno2", argv, envp);
   ```
4. 运行 launcher 捕获 stdout，计算 SHA-256，登录下一关验证。

## 5. 验证方法

- 成功：输出受保护密码文件内容（本关 out_len=11，strip 后 10 字节），hash 稳定且能登录 `utumno3`（`uid=16003`）。
- 失败典型：`Aw..` 退出（argc 检查未过）、无输出/崩溃（栈地址或 ret 偏移错）、`gcc` 临时文件失败（cwd 不可写，改用 `/tmp`）。
- 证据强度：OverTheWire Utumno level 2 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：argv[0] 空串或 argc=0；不同 k 对应不同 envp 索引；ASLR 开启时先泄漏栈/libc；NX 开时用 ROP/RET2PLT。
- 防护：检查 argc/argv 边界、canary、ASLR、NX、禁用自定义 env；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-23
- 来源会话：`20261222-overthewire-pwn-utumno2-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=64b95445b16aa3f074c9e0c90625b363d0c35fa3674b4c617332dc5b9b4de14f`；登录 utumno3 `uid=16003(utumno3)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-utumno-2/utumno2`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261223-overthewire-utumno2-envp-overflow`
- 相关技巧：`pwn/setuid-filename-shellcode-mmap-loader`
- 变更：2026-12-23 初稿（lead，OverTheWire Utumno2）
