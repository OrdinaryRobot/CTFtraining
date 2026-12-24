---
schema_version: 1
session_id: "20261221-overthewire-pwn-maze1-relative-libc-hijack"
title: "OverTheWire Maze level 1: relative libc.so.4 loading hijack"
source: "overthewire"
source_url: "https://overthewire.org/wargames/maze/"
event_year: 2026
platform_challenge_id: "maze1"
category: "pwn"
subcategory: "setuid/relative-shared-library-hijack"
tags: [overthewire, maze, setuid, ld.so, relative-rpath, shared-library-hijack, linux, i386]
difficulty: "D4"
difficulty_prior: "OverTheWire Maze difficulty 5/10; 9 levels; Linux/x86"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T18:06:24+08:00"
ended_at: "2026-12-21T18:08:21+08:00"
elapsed_minutes: 2
time_budget_minutes: 20
reassess_at: "2026-12-21T18:16:24+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  maze1 是 setuid maze2 的 i386 ELF，main 仅 puts('Hello World!')，但 DT_NEEDED 包含 ./libc.so.4。动态链接器会相对当前工作目录加载 ./libc.so.4；在可写目录放入自定义 32 位 libc.so.4（DT_INIT 构造函数直接 open/read/write /etc/maze_pass/maze2），以 maze1 身份运行 /maze/maze1 时库构造函数以 euid=maze2 执行，输出下一关密码。
hypotheses:
  - id: H1
    statement: "maze1 的 DT_NEEDED ./libc.so.4 按 cwd 解析；在可写目录放置自定义 32 位 libc.so.4，运行 /maze/maze1 时构造函数会以 euid=maze2 读取 /etc/maze_pass/maze2 并输出"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "maze1 的 DT_NEEDED 含 ./libc.so.4；在远程 lab 编译带 DT_INIT 的 32 位 libc.so.4（open/read/write /etc/maze_pass/maze2），传到游戏服务器可写目录 /tmp/maze1work/ 后以 maze1 运行 /maze/maze1，构造函数以 euid=maze2 输出密码；输出为 password + 'Hello World!' 拼接，按 'Hello World!' 前截断去掉程序自身 puts 输出后得到 10 字节密码。"
flag_sha256: "04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b"
verification: "自定义 libc.so.4 在 /maze/maze1 加载后输出密码；trim 后 secret_len=10，flag_sha256=04393b43...；用该密码登录 maze2@maze.labs.overthewire.org:2225 成功（uid=15002 maze2，LOGIN_OK）；明文仅存本地 gitignored .private/；自检，无独立验证员。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-21T18:08:21+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-overthewire-pwn-maze1-relative-libc-hijack/scripts/libc_so4.c"
reproduction_cmd: "在远程 lab：gcc -m32 -shared -nostdlib -fPIC -Wl,-init,myinit scripts/libc_so4.c -o libc.so.4；传到游戏服务器可写目录后 cd 该目录并运行 /maze/maze1"
experience_ids: ["EXP-20261221-overthewire-maze1-relative-libc"]
technique_ids: ["pwn/setuid-relative-shared-lib-hijack"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Maze level 1（公开 wargame，difficulty 5/10）：利用 ./libc.so.4 相对路径加载执行自定义共享库构造函数读取 /etc/maze_pass/maze2；仅存所得密码的 SHA-256 到仓库。
- 附件/服务：公开 wargame maze.labs.overthewire.org:2225（SSH maze1）；编译与实验在授权远程 lab 进行；仅操作该公开游戏服务器。
- 关键约束：公开授权 wargame；仅连接 maze.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；D4 时间盒 20 分钟。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/maze/ ；maze1 起始凭据来自上一关 maze0 的合法通关结果。

## 2. 初始思路（在重工具之前）

- 初始判断：maze1 是 setuid maze2 的 i386 ELF，main 仅 puts('Hello World!')，但 DT_NEEDED 包含 ./libc.so.4。动态链接器会相对当前工作目录加载 ./libc.so.4；在可写目录放入自定义 32 位 libc.so.4（DT_INIT 构造函数直接 open/read/write /etc/maze_pass/maze2），以 maze1 身份运行 /maze/maze1 时库构造函数以 euid=maze2 执行，输出下一关密码。
- 假设 H1：maze1 的 DT_NEEDED ./libc.so.4 按 cwd 解析；在可写目录放置自定义 32 位 libc.so.4，运行 /maze/maze1 时构造函数会以 euid=maze2 读取 /etc/maze_pass/maze2 并输出
- 第一个最小实验：在远程 lab 编译 32 位 DT_INIT libc.so.4，经 base64 传到游戏服务器 /tmp/maze1work/，cd 该目录运行 /maze/maze1 并捕获输出；本地 trim NUL 后计算 SHA-256 并验证登录 maze2。
- 时间预算：20 分钟；`reassess_at`：2026-12-21T18:16:24+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 18:06 | 下载 maze1，readelf/objdump | i386 setuid maze2；DT_NEEDED `./libc.so.4`；main 仅 puts | 识别相对库劫持 | 编译自定义 libc.so.4 |
| 18:07 | 远程 lab 编译 32 位 DT_INIT libc.so.4（open/read/write maze2 密码） | 编译成功，DT_INIT=0x1040 | 准备投递 | 传到游戏服务器并运行 |
| 18:07 | base64 上传 /tmp/maze1work/libc.so.4，cd 后运行 /maze/maze1 | 输出 25 字节：密码+换行+`Hello World!`（constructor 先于 puts） | **H1 supported** | 修正解析并验证登录 |
| 18:08 | 按 `Hello World!` 截断得到 10 字节密码；计算 SHA-256；登录 maze2 | `flag_sha256=04393b43...`；`uid=15002(maze2)`、`LOGIN_OK` | solved（D4） | 归档与沉淀 |

工具级细节在 `tool-log.jsonl`（4 行：recon、编译、exploit、verify）。

## 4. 失败与卡点

- 失败分类：无最终失败；解析时第一次误把 `main` 的 `Hello World!` 一起当成密码（constructor 在 main 前输出，造成拼接），修正为以 `Hello World!` 前切分后得到 10 字节密码。
- 现象与证据：raw 25 字节；正确 secret_len=10，SHA-256 与登录 maze2 验证一致。
- 损失时间：约 1 分钟（解析修正）。
- 期间是否偏离授权/流程：否；仅操作公开 OverTheWire Maze 游戏服务器；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，D4，自检；无独立验证员）
- 解法摘要：maze1 是可被 cwd 控制的 `./libc.so.4` 依赖；编译带 DT_INIT 的 32 位 .so，在可写目录运行 setuid 程序，构造函数以 euid=maze2 读取 `/etc/maze_pass/maze2`。
- 关键路径：`scripts/libc_so4.c`、`artifacts/attempts.md`、`tool-log.jsonl`；本地原始二进制 `memory/data/raw/train/pwn/overthewire-maze-1/`（gitignored）。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b`（所得 maze2 密码 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：`/maze/maze1` 加载自定义 libc.so.4 输出密码；trim 后 secret_len=10；用该密码登录 `maze2@maze.labs.overthewire.org:2225` 成功（uid=15002 maze2，LOGIN_OK）。
- 独立复现命令：在已授权远程 lab 编译 `scripts/libc_so4.c` 为 32 位 `libc.so.4`，传到游戏服务器可写目录后运行 `/maze/maze1`（详情见 `artifacts/attempts.md`）。
- 复现结果：`reproduced`（本地可控构造、成功登录验证）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：`DT_NEEDED ./libc.so.4` 这类相对路径依赖可被 cwd 劫持；setuid 程序加载恶意共享库时构造函数/DT_INIT 以高权限执行；输出解析要考虑 constructor 与 main 顺序拼接。
- 适用条件 / 失效条件：需要目标以当前目录解析相对库且 cwd 可写；若使用绝对 RUNPATH、`no-new-privs`、安全加载器/`LD_LIBRARY_PATH` 被忽略等则失效。
- 关联经验：`EXP-20261221-overthewire-maze1-relative-libc`
- 关联技巧：`pwn/setuid-relative-shared-lib-hijack`
- 关联失败：无
- 下次最短改进：继续 Maze2+，练习多阶段 setuid/环境劫持。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/libc_so4.c` | 自定义 libc.so.4 源码（DT_INIT 读密码） | 是 |
| `artifacts/attempts.md` | 分析、编译、投递、解析与登录验证证据 | 是 |
| `tool-log.jsonl` | 4 行 recon/build/attempt/verify | 是 |
| `memory/data/raw/train/pwn/overthewire-maze-1/{maze1,libc.so.4}` | 公开二进制与载荷（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-21 独立验证员复核 — 通过

- 全新上下文的独立验证员在未读取本记录/原脚本/本地密码前，用自己 Maze0 结果得到 maze1 凭据并自行重做本关：编写独立的 32 位 `.init_array` 共享对象（raw int 0x80 syscall）读取 `/etc/maze_pass/maze2`。
- 独立计算结果 `flag_sha256=04393b43bde822193833587b664d888664cedf67d054672784d995dcc86df77b`，与记录一致；独立登录 `maze2` 成功（`uid=15002(maze2)`）。
- 复核原脚本/编译产物可复现（BuildID、25 字节输出与解析一致）；`tool-log.jsonl` 4 行合法 JSON；扫描未发现明文密码泄露。
- 详细报告：`verify-independent.md`。原记录结论与统计口径保持不变；`check_repo.py --strict` PASS。
