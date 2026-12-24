---
schema_version: 1
session_id: "20261221-overthewire-pwn-maze0-toctou-race"
title: "OverTheWire Maze level 0: setuid TOCTOU race"
source: "overthewire"
source_url: "https://overthewire.org/wargames/maze/"
event_year: 2026
platform_challenge_id: "maze0"
category: "pwn"
subcategory: "setuid/toctou-file-race"
tags: [overthewire, maze, setuid, toctou, race-condition, linux, i386, exploit]
difficulty: "D4"
difficulty_prior: "OverTheWire Maze difficulty 5/10; 9 levels; Linux/x86"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T18:01:07+08:00"
ended_at: "2026-12-21T18:04:43+08:00"
elapsed_minutes: 4
time_budget_minutes: 20
reassess_at: "2026-12-21T18:11:07+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  maze0 是 setuid maze1 的 32 位 ELF，无参数。主逻辑：access('/tmp/128ecf542a35ac5270a87dc740918404', R_OK)（用 real uid maze0 检查）通过后 setresuid(euid=maze1) 再 open/read/write 该路径。该路径不存在；直接建普通文件只会回显自己内容。疑似 TOCTOU：在 access 检查与 setresuid 后的 open 之间，把路径从可读普通文件替换成指向 /etc/maze_pass/maze1 的符号链接，使 open 以 euid=maze1 读取密码。
hypotheses:
  - id: H1
    statement: "路径不存在时运行 /maze/maze0 无输出；创建自读普通文件仅打印自己写入的内容，无法直接得到密码"
    status: supported
  - id: H2
    statement: "TOCTOU 竞争：高频在可读普通文件与指向 /etc/maze_pass/maze1 的符号链接间切换路径，可让 open 读到 maze1 密码并输出"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "分析 maze0：access('/tmp/128ecf...',R_OK) 用 real uid maze0 检查后 setresuid(euid=maze1) 再 open/read/write 同一路径。用 Python 启动 2 个竞争线程在可读普通文件与指向 /etc/maze_pass/maze1 的符号链接间高频切换，同时反复执行 /maze/maze0；命中后输出被 trim NUL 得到 10 字节 maze1 密码。"
flag_sha256: "fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098"
verification: "TOCTOU 竞争命中（FOUND_AT_TRY=247，secret_len=10），所得密码 SHA-256=fbd16e...；用该密码成功登录 maze1@maze.labs.overthewire.org:2225（uid=15001 maze1，LOGIN_OK）；明文密码只存本地 gitignored .private/，未入库；自检，无独立验证员。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-21T18:04:43+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-overthewire-pwn-maze0-toctou-race/scripts/exploit_maze0.py"
reproduction_cmd: "在已授权远程 lab 将 scripts/exploit_maze0.py 通过 ssh 管道给 maze0@maze.labs.overthewire.org:2225 的 python3 执行：sshpass -p maze0 ssh -p 2225 maze0@maze.labs.overthewire.org 'python3 - --max-tries 5000 --seconds 20' < scripts/exploit_maze0.py"
experience_ids: ["EXP-20261221-overthewire-maze0-toctou"]
technique_ids: ["pwn/setuid-toctou-access-open-race"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Maze level 0（公开 wargame，difficulty 5/10）：利用 /maze/maze0 的 access→open TOCTOU 竞争读取 /etc/maze_pass/maze1；仅存所得密码的 SHA-256 到仓库，不存明文。
- 附件/服务：公开 wargame 服务器 maze.labs.overthewire.org:2225（SSH maze0/maze0）；二进制与实验在授权远程 lab 进行；所有操作仅限公开游戏环境。
- 关键约束：公开授权 wargame；仅连接 maze.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；D4 时间盒 20 分钟；同 payload_class 3 次失败停手。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/maze/ ；起始凭据为官方公开的 maze0/maze0。

## 2. 初始思路（在重工具之前）

- 初始判断：maze0 是 setuid maze1 的 32 位 ELF，无参数。主逻辑：access('/tmp/128ecf542a35ac5270a87dc740918404', R_OK)（用 real uid maze0 检查）通过后 setresuid(euid=maze1) 再 open/read/write 该路径。该路径不存在；直接建普通文件只会回显自己内容。疑似 TOCTOU：在 access 检查与 setresuid 后的 open 之间，把路径从可读普通文件替换成指向 /etc/maze_pass/maze1 的符号链接，使 open 以 euid=maze1 读取密码。
- 假设 H1：路径不存在时运行 /maze/maze0 无输出；创建自读普通文件仅打印自己写入的内容，无法直接得到密码
- 假设 H2：TOCTOU 竞争：高频在可读普通文件与指向 /etc/maze_pass/maze1 的符号链接间切换路径，可让 open 读到 maze1 密码并输出
- 第一个最小实验：通过 SSH 运行 Python 竞争脚本：一个线程/进程反复创建可读普通文件与符号链接到 /etc/maze_pass/maze1，主循环反复执行 /maze/maze0 捕获输出并计算 SHA-256。
- 时间预算：20 分钟；`reassess_at`：2026-12-21T18:11:07+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 18:01 | 建会话；下载 maze0 到远程 lab，objdump/checksec/strings | setuid maze1 i386 ELF；access(path,R_OK)→setresuid(euid)→open/read/write；路径不存在 | 识别 TOCTOU 候选 | 验证基线与竞争 |
| 18:03 | 登录游戏服务器检查 `/tmp`、`/etc/maze_pass` 并运行 `/maze/maze0` | 路径不存在；密码文件 0400；直接运行无输出 | **H1 supported** | 运行竞争脚本 |
| 18:03 | 在游戏服务器运行 `scripts/exploit_maze0.py`（H2，2 个 racer 线程） | 首次命中 try=1 但输出含 NUL padding（19B）；修正 trim NUL 后 try=247 得 `secret_len=10`、`flag_sha256=fbd16e...` | **H2 supported** | 用密码登录验证 |
| 18:04 | 将密码保存到本地 gitignored `.private/` 并登录 maze1 | `uid=15001(maze1)`；`LOGIN_OK` | 验证通过，solved（D4） | 归档与沉淀 |

工具级细节在 `tool-log.jsonl`（4 行：二进制 recon、基线检查、竞争 exploit、登录验证）。

## 4. 失败与卡点

- 失败分类：无最终失败；第一次输出 `secret_len=19` 是因为程序固定 `write(0x13)` 会写出密码后的 NUL padding，按 `split(b"\0")[0].strip()` 修正后才得到 10 字节密码（`F-KNOW`/`F-VERIFY` 小坑，已纠正）。
- 现象与证据：try=1 的 19 字节输出说明了 `read` 返回值被忽略、固定写 19 字节的细节；修正后稳定命中。
- 损失时间：约 1 分钟（NUL trimming 修正）。
- 期间是否偏离授权/流程：否；仅操作公开 OverTheWire Maze 游戏服务器 maze.labs.overthewire.org:2225；未触碰其他主机；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，self-check only；难度 D4，官方 5/10）
- 解法摘要：
  1. 静态分析确认 `access()` 使用 real uid maze0 检查我们可控的 `/tmp/128ecf...`，随后 `setresuid` 切换到 euid maze1 才 `open()` 同一路径；
  2. 创建 racer 线程反复在“可读普通文件”和“指向 `/etc/maze_pass/maze1` 的符号链接”之间切换；
  3. 循环执行 `/maze/maze0`，命中窗口时 open 跟随符号链接以 maze1 权限读取密码；输出被 NUL padding 截断处理；
  4. 用得到的密码登录 maze1 验证成功。
- 关键脚本/路径：`scripts/exploit_maze0.py`、`artifacts/attempts.md`、`tool-log.jsonl`；本地 binary `memory/data/raw/train/pwn/overthewire-maze-0/maze0`（gitignored）。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`（所得 maze1 密码的 UTF-8 SHA-256；明文只存本地 gitignored `.private/`）。
- 验证方式与结果：竞争命中 `secret_len=10`；用该密码登录 `maze1@maze.labs.overthewire.org:2225` 返回 `uid=15001(maze1)`、`LOGIN_OK`。
- 独立复现命令：在已授权远程 lab 运行 `sshpass -p maze0 ssh -p 2225 maze0@maze.labs.overthewire.org 'python3 - --max-tries 5000 --seconds 20' < scripts/exploit_maze0.py`（需要网络可达公开 wargame）。
- 复现结果：`reproduced`（两次命中，最终 try=247/多次重跑一致；依赖调度时序，非确定性）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：看到先 `access()` 后 `open()`/`setuid` 的固定路径操作，优先考虑 TOCTOU：用“可读普通文件 ↔ 目标权限文件符号链接”的高频切换竞争窗口；读输出时注意程序可能固定 write 长度导致 NUL padding。
- 适用条件 / 失效条件：适用于真实 UID/有效 UID 分离的 setuid 程序且检查与使用存在时间差；若使用 `openat`/`O_NOFOLLOW`/提前校验或不可控路径则失效。
- 关联经验：`EXP-20261221-overthewire-maze0-toctou`
- 关联技巧：`pwn/setuid-toctou-access-open-race`
- 关联失败：无
- 下次最短改进：继续 Maze1+，并学习用 inotify/信号或 ptrace 精确控制 race 窗口。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/exploit_maze0.py` | TOCTOU 竞争 exploit，只打印长度/SHA-256 | 是（无明文密码） |
| `artifacts/attempts.md` | 静态分析、竞争过程、命中数据与登录验证 | 是 |
| `tool-log.jsonl` | 4 行 recon/research/attempt/verify | 是 |
| `memory/data/raw/train/pwn/overthewire-maze-0/maze0` | 公开游戏二进制本地副本（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过（公开 wargame；明文密码未入库）
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-21 独立验证员复核 — 通过

- 全新上下文的独立验证员在未读取本记录/原脚本/本地密码前，自行用不同的 C 实现（`renameat2(RENAME_EXCHANGE)` + CPU 亲和性）重做 TOCTOU 竞争。
- 独立计算结果 `flag_sha256=fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`，与记录一致；独立登录 `maze1` 成功（`uid=15001(maze1)`）。
- 复核原脚本可重跑复现；`tool-log.jsonl` 4 行合法 JSON；扫描未发现明文密码泄露。
- 详细报告：`verify-independent.md`。原记录结论与统计口径保持不变；`check_repo.py --strict` PASS。
