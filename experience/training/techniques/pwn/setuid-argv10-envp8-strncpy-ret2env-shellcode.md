---
schema_version: 1
technique_id: "pwn/setuid-argv10-envp8-strncpy-ret2env-shellcode"
name: "argv[10]=envp[8] 的 strncpy 20B 栈覆盖 + env 内无 NUL shellcode"
category: pwn
subcategory: "setuid/argv-envp/stack-overflow"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；argc==1 且 argv[0] 可为空时 argv[10] 落到 envp[8]"
  - "目标函数对参数做 strlen>19 ? strncpy(dst, src, 20) : strcpy(dst, src)，dst 为 ~12B 栈缓冲区"
  - "栈可执行；non-PIE 且 ASLR 关闭或栈地址可测；env 字符串不得含 NUL"
tools: ["objdump", "gdb", "gcc -m32", "python3", "sshpass"]
verified_on: "2026-12-24"
last_reviewed: ""
source_sessions:
  - "20261224-overthewire-pwn-utumno5-exploit"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [pwn, setuid, argv, envp, strncpy, stack-overflow, shellcode, i386, overthewire, utumno]
---

# 技巧：argv[10]=envp[8] 的 strncpy 20B 栈覆盖 + env 内无 NUL shellcode

## 1. 一句话说明

利用 `argc==1` 空 `argv[0]` 让 `argv[10]` 指向 `envp[8]`；若目标以 `strncpy(buf, p, 20)` 拷贝到 12B buffer，则 20 字节恰好覆盖 saved ret。把 shellcode 放在环境字符串偏移 20 之后，令返回地址指向 `envp[8]+20` 即可执行。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | main 检查 `argc==1 && argv[0][0]==0`；随后取 `argv[10]`；子函数有 12B buffer 与 `strncpy(...,20)`/`strcpy` 分支 |
| 前提 | 授权靶场；能构造 `argv={"",0}` + 9 个 env；non-PIE/ASLR=0；栈可执行；能 gdb 测 env 地址 |
| 失效/不适用 | env 不可控/过滤 NUL；ASLR 开启且无栈泄漏；栈 NX 且无 ROP；argv[10] 不落到 envp[8]；未授权目标 |
| 常见误判 | 忘记被劫持函数返回时 EAX 不一定是 0（`strncpy` 后 eax=dest）；用 `mov al,imm` 设 syscall 号前必须保证高位为 0；修改 payload 长度后忘记重新测 env 地址 |

## 3. 侦察与确认

1. 反汇编 main：确认 `cmp [ebp+8],1`、检查 `argv[0][0]==0`、读取 `argv[10]` (`[argv+0x28]`) 并调用子函数。
2. 反汇编子函数：找出缓冲大小、`strlen` 分支与 `strncpy(...,20)`；计算 ret 偏移（buffer+16）。
3. 用 C launcher `argv={"",0}`、`envp={"A0=1".."A7=1",payload,0}` 在 gdb 中 `set follow-exec-mode same`，断在子函数，测 `argv[10]/envp[8]` 地址与 ebp。
4. 构造 55B 级 payload：`"A"*16 + p32(envp8+20) + null-free shellcode`；字符串长度 >19 走 strncpy 分支。

## 4. 步骤（最小可复现）

1. 编写 launcher C 程序读取 `/tmp/payload.bin`（其中无 NUL），设 `av={"",0}`、`ep={"A0=1".."A7=1",payload,0}`，`execve("/utumno/utumno5",av,ep)`。
2. shellcode：`xor eax,eax` 后 `setreuid(uid,uid)`（用 `xor reg; mov reg16` 写入 uid 避免 0x00），再 `execve("/bin/sh", ["/bin/sh",NULL], NULL)`；libc `/bin/sh` 固定时直接 `mov ebx, imm32`。
3. 计算出 `envp8+20` 并写入 payload[16:20]；确保整串无 NUL。
4. 运行 launcher，延迟向 stdin 写 `cat /etc/utumno_pass/<next>; exit`，捕获输出并登录验证。
5. 若 shellcode 长度改变，重复 gdb 测量更新 `envp8`。

## 5. 验证方法

- 成功：shell 下 `id` 显示目标 euid（如 16006），读取下一关密码成功（out_len=11，strip 后 10B），hash 稳定。
- 失败典型：shell 弹出但 Permission denied（eax 未清零导致 setreuid 调用号错误）；SIGSEGV（env 地址随长度变化未重测）；无输出（argv[10] 未指向 envp[8] 或 strlen 分支选错）。
- 证据强度：OverTheWire Utumno level 5 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：len ≤19 时 `strcpy` 也会溢出，但会写入 NUL 到 ret 第 4 字节；若 ret 高字节本来就 0（如低地址 binary/non-PIE 0x0804xxxx? 高字节 0x08，不是 0）需注意。
- 防护：检查 argv 边界、canary、ASLR、NX、过滤环境变量中的二进制字节。
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-24
- 来源会话：`20261224-overthewire-pwn-utumno5-exploit`
- 关键数据：envp[8]=0xffffdfb0、sc=0xffffdfc4、payload=55B；`secret_len=10`；`flag_sha256=0eca3a238fd4b2b75c8309aec1b7c7bac85452a86a47ea4151315ec711a241ad`；登录 `utumno6` `uid=16006`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-utumno-5/utumno5`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261224-overthewire-utumno5-strncpy-envp-shellcode`
- 相关技巧：`pwn/setuid-stack-overflow-argv10-envp8`
- 变更：2026-12-24 初稿（lead，OverTheWire Utumno5）
