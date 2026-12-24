---
schema_version: 1
technique_id: "pwn/self-decrypting-stack-shellcode-argv-magic"
name: "静态 setuid 自解密 shellcode：识别 argc 分支、XOR stage 与 argv magic 校验"
category: pwn
subcategory: "setuid/self-decrypting-shellcode"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；可分析静态或动态二进制"
  - "程序存在自修改代码段（mprotect RWX + XOR loop）或混淆的 stage2"
  - "有 argc/argv 条件校验且可构造满足条件的字节串"
tools: ["objdump", "readelf", "python3", "sshpass"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-overthewire-pwn-maze3-analysis"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, self-modifying, shellcode, xor, argv, i386, overthewire, maze]
---

# 技巧：静态 setuid 自解密 shellcode：识别 argc 分支、XOR stage 与 argv magic 校验

## 1. 一句话说明

小型静态 setuid 二进制常把真正的逻辑藏在自修改阶段：先检查 `argc`，`mprotect` 文本页为 RWX，再用 XOR 循环原地解密下一段代码并跳入。静态 dump + 解密后反汇编即可读出 magic 常量（如 `argv[1][0:4] == 0x1337c0de`）与 `setreuid`/`execve` 行为，然后构造满足条件的 `argv` 并喂标准输入。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 小体积静态 ELF；`_start` 有 `pop eax; dec eax; jne` 分支；出现 `int 0x80` 的 `mprotect(..., 7)` + 循环 `xor` 解码；字符串提示等 |
| 前提 | 公开授权 wargame/自建靶场；能计算静态 VA→文件偏移；可构造任意非 NUL argv 字节（Python `os.execve` bytes） |
| 失效/不适用 | ASLR/NX/CET 不允许执行解密段；校验 magic 含 NUL 无法放入 argv 字符串；存在签名/时间/环境校验 |
| 常见误判 | 把 `argc==1` 的提示误认为题目要求；忽略 `_start` 中 `pop` 消耗栈顶后 `fine` 又 `pop` 消耗 argv[0]；直接运行可执行文件未按 magic 传参 |

## 3. 侦察与确认

1. `file` / `checksec` / `readelf -h -l -S` 看静态/动态、入口、段偏移；
2. 反汇编 `_start`，识别 `argc` 判断与分支；
3. 定位 mprotect（eax=125）与 XOR 解密循环：记录目标 VA、长度、key；
4. 按 ELF 程序头将 VA 换算为文件偏移，在副本上执行同样 XOR 解密并 `objdump --start-address` 反汇编 stage2；
5. 从 stage2 读出 argv 校验 magic、setreuid 值、execve 路径与参数布局；
6. 构造 Python exploit：fork 子进程 `execve` 目标（`argv[1]` 放 magic 小端字节），父进程通过 pipe 向子进程 stdin 写 `cat <passfile>\nexit\n`。

## 4. 步骤（最小可复现）

```python
# stage2 逻辑：pop eax(argv[1]); cmp [eax], 0x1337c0de; jne exit
#              setreuid(15004,15004); execve("//bin//sh", ["//bin//sh", NULL], NULL)
import os
r, w = os.pipe()
pid = os.fork()
if pid == 0:
    os.dup2(r, 0); os.close(r); os.close(w)
    os.execve(b"/maze/maze3", [b"/maze/maze3", bytes.fromhex("dec03713")], os.environ)
os.close(r)
os.write(w, b"cat /etc/maze_pass/maze4\nexit\n")
os.close(w)
os.waitpid(pid, 0)
```

## 5. 验证方法

- 成功：输出受保护文件内容（本关 11 字节含换行，trim 后 10 字节），SHA-256 稳定，且可用该密码登录 `maze4`（`uid=15004`）。
- 失败典型：exit code 1（magic 不匹配）、`Bad system call`/段错误（解密偏移或 mprotect 未生效）、shell 权限退回低权限（setreuid 未到目标）。
- 证据强度：OverTheWire Maze level 3 公开 wargame 实测（首次即通过；自检无独立验证员）。

## 6. 变体与边界

- 变体：多轮 XOR/加减/RC4 自解密、`mmap` 可执行内存、`argv` 校验长度/多字段、stage2 直接 syscall 读 flag 而非 exec shell；
- 防护：NX + 只读 text、完整完整性校验、seccomp 限制 open/execve、ASLR；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-21
- 来源会话：`20261221-overthewire-pwn-maze3-analysis`
- 关键数据：`secret_len=10`；`flag_sha256=45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`；登录 maze4 返回 `uid=15004(maze4)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-3/maze3`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-overthewire-maze3-selfdecrypt`
- 相关技巧：`pwn/stack-8byte-shellcode-argv-loader`、`pwn/setuid-relative-shared-lib-hijack`
- 变更：2026-12-21 初稿（lead，OverTheWire Maze3）
