---
schema_version: 1
session_id: "20261221-overthewire-pwn-maze3-analysis"
title: "OverTheWire Maze level 3: setuid maze4 exploitation"
source: "overthewire"
source_url: "https://overthewire.org/wargames/maze/"
event_year: 2026
platform_challenge_id: "maze3"
category: "pwn"
subcategory: "setuid/self-modifying-shellcode"
tags: [overthewire, maze, setuid, self-modifying, shellcode, execve, i386]
difficulty: "D4"
difficulty_prior: "OverTheWire Maze difficulty 5/10; 9 levels; Linux/x86"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T18:42:32+08:00"
ended_at: "2026-12-21T18:44:45+08:00"
elapsed_minutes: 2
time_budget_minutes: 20
reassess_at: "2026-12-21T18:52:32+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  maze3 是静态链接 i386 setuid maze4。_start: pop eax(argc); dec eax; jne fine（argc==1 打印 './level4 ev0lcmds!' 退出）。fine: mprotect 文本页 RWX；以 0x12345678 XOR 解密 0x804906b 起 0x38 dwords；落入解密后代码：pop eax(argv[1])；比较 [eax] 与 0x1337c0de，不等退出；相等则 setreuid(0x3a9c=15004) 并构造 '/bin//sh' execve。需以 argc>=2、argv[1] 前 4 字节为 little-endian 0x1337c0de 运行，再向得到的 shell 喂 cat /etc/maze_pass/maze4。
hypotheses:
  - id: H1
    statement: "向 /maze/maze3 传 argv[1]=bytes.fromhex('dec03713') 并用 fork+pipe 喂标准输入 'cat /etc/maze_pass/maze4\\nexit\\n'，解密后的 shellcode 会 setreuid 到 maze4 并 exec shell，从而读出 maze4 密码"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "maze3 为静态 setuid maze4：argc!=1 时 mprotect 文本页 RWX，并以 0x12345678 XOR 解密 0x804906b 处 0x38 dwords；解密后 pop argv[1] 校验首个 dword==0x1337c0de，匹配则 setreuid(15004) 并 execve('//bin//sh')。用 fork+pipe 以 argv[1]=dec03713 运行 /maze/maze3，向 shell 喂 'cat /etc/maze_pass/maze4; exit' 得到密码。"
flag_sha256: "45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742"
verification: "主解输出 raw_len=11（10 字节密码+换行），flag_sha256=45e88ff5...；用该密码登录 maze4@maze.labs.overthewire.org:2225 成功（uid=15004 maze4，LOGIN_OK）；明文密码只存本地 gitignored .private/；自检，无独立验证员。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-21T18:44:45+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-overthewire-pwn-maze3-analysis/scripts/exploit_maze3.py"
reproduction_cmd: "在已授权远程 lab 将 scripts/exploit_maze3.py 管道给 maze3@maze.labs.overthewire.org:2225 的 python3 执行：sshpass -f <maze3.pw> ssh -p 2225 maze3@maze.labs.overthewire.org 'python3 -' < scripts/exploit_maze3.py"
experience_ids: ["EXP-20261221-overthewire-maze3-selfdecrypt"]
technique_ids: ["pwn/self-decrypting-stack-shellcode-argv-magic"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Maze level 3（公开 wargame，difficulty 5/10）：分析自解密 setuid maze4 的 /maze/maze3，构造满足 argv[1][0:4]==0x1337c0de 的调用并读取 /etc/maze_pass/maze4；仅存所得密码 SHA-256。
- 附件/服务：公开 wargame maze.labs.overthewire.org:2225（SSH maze3）；分析与脚本在授权远程 lab/本地完成；仅操作该公开游戏服务器。
- 关键约束：公开授权 wargame；仅连接 maze.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；D4 时间盒 20 分钟。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/maze/ ；maze3 凭据来自上一层合法结果。

## 2. 初始思路（在重工具之前）

- 初始判断：maze3 是静态链接 i386 setuid maze4。_start: pop eax(argc); dec eax; jne fine（argc==1 打印 './level4 ev0lcmds!' 退出）。fine: mprotect 文本页 RWX；以 0x12345678 XOR 解密 0x804906b 起 0x38 dwords；落入解密后代码：pop eax(argv[1])；比较 [eax] 与 0x1337c0de，不等退出；相等则 setreuid(0x3a9c=15004) 并构造 '/bin//sh' execve。需以 argc>=2、argv[1] 前 4 字节为 little-endian 0x1337c0de 运行，再向得到的 shell 喂 cat /etc/maze_pass/maze4。
- 假设 H1：向 /maze/maze3 传 argv[1]=bytes.fromhex('dec03713') 并用 fork+pipe 喂标准输入 'cat /etc/maze_pass/maze4\nexit\n'，解密后的 shellcode 会 setreuid 到 maze4 并 exec shell，从而读出 maze4 密码
- 第一个最小实验：用 Python fork+pipe 在游戏服务器运行 /maze/maze3，argv[1]=bytes.fromhex('dec03713')，stdin 提供 cat /etc/maze_pass/maze4; exit；捕获输出 trim 后计算 SHA-256 并登录 maze4 验证。
- 时间预算：20 分钟；`reassess_at`：2026-12-21T18:52:32+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 18:42 | 下载 maze3，静态分析，XOR 解密 0x804906b 阶段并反汇编 | argc!=1 → mprotect RWX；解密后校验 argv[1][0:4]==0x1337c0de → setreuid(15004)+execve(/bin//sh) | 确定利用条件 | 构造 fork+pipe 输入 |
| 18:43 | 编写并运行 `scripts/exploit_maze3.py` | raw_len=11、secret_len=10、`flag_sha256=45e88ff5...` | **H1 supported** | 登录验证 |
| 18:44 | 用所得密码登录 maze4 | `uid=15004(maze4)`、`LOGIN_OK` | 验证通过，solved（D4） | 归档沉淀 |

工具级细节在 `tool-log.jsonl`（3 行：recon、exploit、verify）。

## 4. 失败与卡点

- 失败分类：无（一次成功）；需要正确解析自修改代码：mprotect 后 XOR 0x12345678 解密 stage2，且 `argv[1]` 首 4 字节需为小端 0x1337c0de（字节中无 NUL，可作 argv 字符串传递）。
- 现象与证据：raw_len=11；登录 maze4 成功。
- 损失时间：0。
- 是否偏离授权/流程：否；仅公开 OverTheWire Maze 游戏服务器；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，D4，自检；无独立验证员）
- 解法摘要：fork 子进程 execve `/maze/maze3` 并传入 `argv[1]=dec03713`，父进程通过 pipe 向子进程 stdin 写入 `cat /etc/maze_pass/maze4\nexit\n`；解密后的 shellcode 校验通过后 setreuid(15004) 并 exec `/bin//sh`，shell 输出密码。
- 关键路径：`scripts/exploit_maze3.py`、`artifacts/attempts.md`、`tool-log.jsonl`；本地 raw 二进制 `memory/data/raw/train/pwn/overthewire-maze-3/maze3`（gitignored）。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`（所得 maze4 密码 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：程序输出 11 字节（10 字节秘密+换行）；登录 `maze4` 成功（uid=15004）。
- 独立复现命令：在已授权远程 lab 管道执行 `scripts/exploit_maze3.py`（见 front matter reproduction_cmd）。
- 复现结果：`reproduced`（确定性，一次成功）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：静态小型 setuid 题先识别 `_start` 的 argc 分支和自修改（mprotect + XOR）；把解密后的 stage dump 出来反汇编，直接读出校验 magic（0x1337c0de）和后续 execve/setreuid 逻辑；用 fork+pipe 给得到的 shell 喂命令。
- 适用条件 / 失效条件：适用于静态链接、无 PIE/无 canary、可写可执行文本段或已 mprotect RWX 的题；有 ASLR/NX/CET 或严格 seccomp 时需其他路线。
- 关联经验：`EXP-20261221-overthewire-maze3-selfdecrypt`
- 关联技巧：`pwn/self-decrypting-stack-shellcode-argv-magic`
- 关联失败：无
- 下次最短改进：继续 Maze4+，练习 XORT、多层解密与 shell 权限持久化。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/exploit_maze3.py` | fork+pipe + 特殊 argv exploit | 是（无明文密码） |
| `artifacts/attempts.md` | 静态分析、解密结果、payload 与验证 | 是 |
| `tool-log.jsonl` | 3 行 recon/attempt/verify | 是 |
| `memory/data/raw/train/pwn/overthewire-maze-3/maze3` | 公开二进制本地副本（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-22 独立验证员复核 — 通过

- 全新上下文独立验证员未读取主解脚本/记录前，自行重做 Maze3，独立计算 `flag_sha256=45e88ff50680c5e7e2a17dfa5a7a1c1c0924b2cd0c6494de54e41d24456b8742`，与记录一致；独立登录 `maze4` 成功（`uid=15004(maze4)`）。
- 复核原脚本可复现记录哈希；`tool-log.jsonl` 合法、无明文密码泄露；详细报告：`verify-independent.md`。原记录结论未改动；`check_repo.py --strict` PASS。
