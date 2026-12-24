---
schema_version: 1
session_id: "20261221-overthewire-pwn-maze2-analysis"
title: "OverTheWire Maze level 2: setuid maze3 exploitation"
source: "overthewire"
source_url: "https://overthewire.org/wargames/maze/"
event_year: 2026
platform_challenge_id: "maze2"
category: "pwn"
subcategory: "setuid/stack-shellcode"
tags: [overthewire, maze, setuid, shellcode, stack-exec, i386, 8-byte]
difficulty: "D4"
difficulty_prior: "OverTheWire Maze difficulty 5/10; 9 levels; Linux/x86"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T18:39:51+08:00"
ended_at: "2026-12-21T18:41:56+08:00"
elapsed_minutes: 2
time_budget_minutes: 20
reassess_at: "2026-12-21T18:49:51+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  maze2 是 setuid maze3 的 i386 ELF，要求 argc==2；把 argv[1] 用 strncpy 复制 8 字节到栈上 buf，然后 call eax 执行栈上 buf（栈可执行）。8 字节 shellcode 无法直接做完整 open/read/write，可用 6 字节 loader `mov eax,[esp+4]; jmp [eax]`：进入 buf 时 [esp+4] 是保存的 argv 指针，[eax] 是 argv[0] 指针；用 Python os.execve 将长 shellcode 放在 argv[0]，把 8 字节 loader + /etc/maze_pass/maze3 路径放在 argv[1]。长 shellcode 通过 eax(argv 指针) -> argv[1]+8 取路径，再用 int 0x80 做 open/read/write。
hypotheses:
  - id: H1
    statement: "strncpy 8 字节到栈后可执行 buf；6 字节 loader 从 [esp+4] 取 argv 指针并 jmp [argv] 执行 argv[0] 长 shellcode，可读取 /etc/maze_pass/maze3"
    status: supported
  - id: H2
    statement: "若 os.execve 不接受 bytes argv 或 shellcode 含 NUL，改用 env/C 封装或 null-free 改写可完成利用"
    status: open
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "maze2 将 argv[1] 前 8 字节 strncpy 到栈上可执行 buf 并 call buf。用 8 字节 loader `mov eax,[esp+4]; jmp dword [eax]` 取保存的 argv 指针并跳到 argv[0]；用 Python os.execve 将 null-free 长 shellcode 放入 argv[0]，将 loader + /etc/maze_pass/maze3 路径放入 argv[1]。长 shellcode 从 argv[1]+8 取路径，用 int 0x80 执行 open/read/write 输出 maze3 密码。"
flag_sha256: "ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3"
verification: "主解输出 raw_len=11（10 字节密码+换行），flag_sha256=ede0a022...；用该密码登录 maze3@maze.labs.overthewire.org:2225 成功（uid=15003 maze3，LOGIN_OK）；明文密码只存本地 gitignored .private/；自检，无独立验证员（可后续补独立复核）。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-21T18:41:56+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-overthewire-pwn-maze2-analysis/scripts/exploit_maze2.py"
reproduction_cmd: "在已授权远程 lab 将 scripts/exploit_maze2.py 通过 ssh 管道给 maze2@maze.labs.overthewire.org:2225 的 python3 执行（使用已获得 maze2 凭据）：sshpass -f <maze2.pw> ssh -p 2225 maze2@maze.labs.overthewire.org 'python3 -' < scripts/exploit_maze2.py"
experience_ids: ["EXP-20261221-overthewire-maze2-shellcode", "EXP-20261221-overthewire-maze0-toctou"]
technique_ids: ["pwn/stack-8byte-shellcode-argv-loader"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Maze level 2（公开 wargame，difficulty 5/10）：分析 setuid maze3 的 /maze/maze2，利用 8 字节栈上 shellcode 限制读取 /etc/maze_pass/maze3；仅存所得密码 SHA-256。
- 附件/服务：公开 wargame maze.labs.overthewire.org:2225（SSH maze2，基于上一关结果）；分析与脚本在授权远程 lab/本地完成；仅操作该公开游戏服务器。
- 关键约束：公开授权 wargame；仅连接 maze.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；D4 时间盒 20 分钟。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/maze/ ；maze2 凭据来自上一层合法结果。

## 2. 初始思路（在重工具之前）

- 初始判断：maze2 是 setuid maze3 的 i386 ELF，要求 argc==2；把 argv[1] 用 strncpy 复制 8 字节到栈上 buf，然后 call eax 执行栈上 buf（栈可执行）。8 字节 shellcode 无法直接做完整 open/read/write，可用 6 字节 loader `mov eax,[esp+4]; jmp [eax]`：进入 buf 时 [esp+4] 是保存的 argv 指针，[eax] 是 argv[0] 指针；用 Python os.execve 将长 shellcode 放在 argv[0]，把 8 字节 loader + /etc/maze_pass/maze3 路径放在 argv[1]。长 shellcode 通过 eax(argv 指针) -> argv[1]+8 取路径，再用 int 0x80 做 open/read/write。
- 假设 H1：strncpy 8 字节到栈后可执行 buf；6 字节 loader 从 [esp+4] 取 argv 指针并 jmp [argv] 执行 argv[0] 长 shellcode，可读取 /etc/maze_pass/maze3
- 假设 H2：若 os.execve 不接受 bytes argv 或 shellcode 含 NUL，改用 env/C 封装或 null-free 改写可完成利用
- 第一个最小实验：生成 8 字节 loader 与 null-free 长 shellcode，Python os.execve 传 [长shellcode, loader+flag路径] 运行 /maze/maze2，捕获输出并计算 SHA-256，随后登录 maze3 验证。
- 时间预算：20 分钟；`reassess_at`：2026-12-21T18:49:51+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 18:39 | 建会话；下载 maze2，checksec/strings/objdump | setuid maze3 i386；argc==2；strncpy(buf,argv[1],8)；call eax；栈可执行 | 识别 8 字节栈 shellcode 题 | 设计 loader + argv[0] 长 shellcode |
| 18:41 | 编写 `scripts/exploit_maze2.py`，在游戏服务器运行 `python3 -` | 首次运行即成功：raw_len=11、secret_len=10、`flag_sha256=ede0a022...` | **H1 supported** | 登录验证 |
| 18:42 | 用所得密码登录 maze3 | `uid=15003(maze3)`；`LOGIN_OK` | 验证通过，solved（D4） | 归档沉淀 |

工具级细节在 `tool-log.jsonl`（3 行：recon、exploit、verify）。

## 4. 失败与卡点

- 失败分类：无（一次成功）；设计阶段确认了 `[esp+4]=argv` 与 `argv[0]` 可控（os.execve bytes argv）以及 shellcode 无 NUL 字节。
- 现象与证据：raw_len=11（密码 10B+newline）；哈希匹配登录成功。
- 损失时间：0。
- 是否偏离授权/流程：否；仅操作公开 OverTheWire Maze 游戏服务器；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，D4，自检；无独立验证员）
- 解法摘要：8 字节 loader `mov eax,[esp+4]; jmp [eax]` 从栈取 argv 指针跳到 argv[0] 长 shellcode；argv[1] 后接 `/etc/maze_pass/maze3`；长 shellcode 从 `argv[1]+8` 取路径，int 0x80 open/read/write 输出密码。
- 关键路径：`scripts/exploit_maze2.py`、`artifacts/attempts.md`、`tool-log.jsonl`；本地 raw 二进制 `memory/data/raw/train/pwn/overthewire-maze-2/maze2`（gitignored）。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`（所得 maze3 密码的 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：程序输出 11 字节（10 字节密码+换行）；用该密码登录 `maze3@maze.labs.overthewire.org:2225` 成功（`uid=15003(maze3)`）。
- 独立复现命令：在已授权远程 lab 将 `scripts/exploit_maze2.py` 用 `sshpass` 管道给游戏服务器 `python3 -`（见 `artifacts/attempts.md`）。
- 复现结果：`reproduced`（确定性，首次即通过）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：超短栈 shellcode 限制下，可利用调用时刻栈上已保存的 `argv` 指针（`[esp+4]`）写 loader 跳到 `argv[0]` 长 shellcode；用 `os.execve` 的自定义 `argv[0]` 传任意无 NUL shellcode。
- 适用条件 / 失效条件：适用于 argc/寄存器/栈布局可预测、栈可执行、argv[0] 可控；若 NX/ASLR/CET/argv 清理或 shellcode 需含 NUL 则需改写（或使用编码/自修改）。
- 关联经验：`EXP-20261221-overthewire-maze2-shellcode`
- 关联技巧：`pwn/stack-8byte-shellcode-argv-loader`
- 关联失败：无
- 下次最短改进：继续 Maze3+，练习 NX/ASLR 下的 ROP/SROP 或 argv 长度约束变体。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/exploit_maze2.py` | 8 字节 loader + null-free 长 shellcode 复现脚本 | 是（无明文密码） |
| `artifacts/attempts.md` | 静态分析、payload 说明、输出与登录验证 | 是 |
| `tool-log.jsonl` | 3 行 recon/attempt/verify | 是 |
| `memory/data/raw/train/pwn/overthewire-maze-2/maze2` | 公开二进制本地副本（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-22 独立验证员复核 — 通过

- 全新上下文独立验证员未读取主解脚本/记录前，自行重做 Maze2，独立计算 `flag_sha256=ede0a022e5fa911bf91b68e131fa406d62866ce929df8c1c7236f3ef54f2e9b3`，与记录一致；独立登录 `maze3` 成功（`uid=15003(maze3)`）。
- 复核原脚本可复现记录哈希；`tool-log.jsonl` 合法、无明文密码泄露；详细报告：`verify-independent.md`。原记录结论未改动；`check_repo.py --strict` PASS。
