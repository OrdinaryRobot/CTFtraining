---
schema_version: 1
technique_id: "pwn/setuid-input-transform-invert-pty-shell"
name: "可逆输入变换校验反推 key 与 PTY 交互触发 setuid shell"
category: pwn
subcategory: "setuid/input-validation"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；可分析汇编/源码"
  - "校验函数对各字节做可逆变换（线性/位置相关）；存在长度/格式约束"
  - "程序通过后以高权限启动 shell/system；需交互式输入避免 stdio 预读"
tools: ["objdump", "python3", "pty", "sshpass"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-overthewire-pwn-maze5-exploit"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, input-validation, pty, reverse, i386, overthewire, maze]
---

# 技巧：可逆输入变换校验反推 key 与 PTY 交互触发 setuid shell

## 1. 一句话说明

遇到 `foo(username, key)` 这类逐字节变换校验，先还原公式 `buf[i] = init[i] - (2*i + username[i] - 0x41)`；选取使变换项为 0 的输入（如全 `'A'`）可从初始串直接反推 key；校验通过后若程序调用 `system("/bin/sh")`，用 PTY 与 `/maze/maze5` 交互（避免 `scanf` 的 stdio 读缓冲吃掉后续 shell 命令）。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 程序读固定长度输入并逐字节比较/变换；存在 `setreuid(geteuid(),geteuid())` + `system("/bin/sh")`；反调试 `ptrace(PTRACE_TRACEME)` |
| 前提 | 公开授权 wargame/自建靶场；能反汇编并写出逆变换；能通过 PTY 提供分步输入 |
| 失效/不适用 | 变换含哈希/非线性/跨字节依赖（需 z3/暴力）、输入被严格控制、无 shell/被 seccomp 限制 |
| 常见误判 | 把全部输入一次性写入管道导致 stdio `scanf` 预读缓冲，后续 `/bin/sh` 收不到命令（表现为挂起/无输出）；用 gdb 调试触发 ptrace 失败 |

## 3. 侦察与确认

1. `objdump -d -M intel` 看 `main` 的输入长度/`scanf` 格式字符串、反调试 `ptrace` 调用与成功路径；
2. 反汇编校验函数：记录初始常量串（本关 `printlol`）与逐字节公式；
3. 选令公式中 username 项为 0 的字节（`0x41 'A'`），计算 `key[i] = init[i] - 2*i`；
4. 检查 `main` 成功路径的权限提升（`setreuid(geteuid(),geteuid())`）与 `system("/bin/sh")`。

## 4. 步骤（最小可复现）

1. 推导：`init="printlol"`, username=`"AAAAAAAA"` → `key="ppehlbc^"`（8 字节，满足 `strlen==8`）。
2. 用 Python `pty.fork()` 启动 `/maze/maze5`，依次读取 `Username: ` 发送 `AAAAAAAA\n`，读取 `Key: ` 发送 `ppehlbc^\n`。
3. 等待 `Yeh, here's your shell` 后发送 `printf 'PW:'; cat /etc/maze_pass/maze6; echo; exit\n`。
4. 解析 PTY 输出中的 `PW:([A-Za-z0-9]{10})`，计算 SHA-256，登录下一关验证。

## 5. 验证方法

- 成功：PTY 输出含 `Yeh, here's your shell` 及 `PW:` 后 10 字符密码；可用它登录 `maze6`（`uid=15006`）。
- 失败典型：`Wrong length you!`（长度不等于 8）、`Nah, wrong.`（key 推导错）、`nahnah...`（ptrace 检测到调试器）、挂起无输出（stdio 预读或未用 PTY）。
- 证据强度：OverTheWire Maze level 5 公开 wargame 实测（首次即通过；自检无独立验证员）。

## 6. 变体与边界

- 变体：多个字符约束联立（用 z3/线性代数）、位置相关异或/加法、状态机校验；
- 防护：哈希校验、反调试多手段、禁止 shell、seccomp 限制 open/execve；
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-21
- 来源会话：`20261221-overthewire-pwn-maze5-exploit`
- 关键数据：`secret_len=10`；`flag_sha256=d13f01c860ba51ceae50354a2c3f1edd32792f9cd5b2888da3cbb2acbcf7586f`；登录 maze6 返回 `uid=15006(maze6)`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-maze-5/maze5`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-overthewire-maze5-input-invert`
- 相关技巧：`pwn/self-decrypting-stack-shellcode-argv-magic`、`pwn/stack-8byte-shellcode-argv-loader`
- 变更：2026-12-21 初稿（lead，OverTheWire Maze5）
