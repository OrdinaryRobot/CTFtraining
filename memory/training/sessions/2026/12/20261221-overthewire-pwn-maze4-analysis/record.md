---
schema_version: 1
session_id: "20261221-overthewire-pwn-maze4-analysis"
title: "OverTheWire Maze level 4: setuid maze5 exploitation"
source: "overthewire"
source_url: "https://overthewire.org/wargames/maze/"
event_year: 2026
platform_challenge_id: "maze4"
category: "pwn"
subcategory: "setuid/custom-elf-exec"
tags: [overthewire, maze, setuid, elf, shellcode, i386, file-check]
difficulty: "D4"
difficulty_prior: "OverTheWire Maze difficulty 5/10; 9 levels; Linux/x86"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T18:59:43+08:00"
ended_at: "2026-12-21T20:31:00+08:00"
elapsed_minutes: 4
time_budget_minutes: 20
reassess_at: "2026-12-21T19:09:43+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  maze4 是 setuid maze5 的 i386 ELF，argc==2，argv[1] 为待检查文件路径。读取文件前 0x34 字节：用 e_phoff([0x1c]) lseek 后读取首个 32 字节 program header；要求 p_paddr(偏移0x0c) == 文件字节[7]*字节[8]；要求 stat st_size <= 0x7b(123)；通过后 puts('valid file, executing') 并 execv(argv[1], NULL)。可构造 <=123 字节的极小 ELF：e_ident[7]=e_ident[8]=0 且 p_paddr=0，PT_LOAD 映射自身，entry 指向尾部 shellcode：setreuid(15005,15005) 后 execve('//bin//sh')；运行 `/maze/maze4 /tmp/maze4work/tiny` 并通过 stdin 喂 `cat /etc/maze_pass/maze5; exit`。
hypotheses:
  - id: H1
    statement: "构造 <=123 字节的 ELF（p_paddr==bytes[7]*bytes[8]==0，PT_LOAD 自映射，入口 shellcode setreuid(15005)+execve('/bin//sh')），经 /maze/maze4 校验后 execv 执行可读取 /etc/maze_pass/maze5"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "分析 maze4：读取 argv[1] 前 52B 与首个 Phdr，要求 p_paddr==elf_hdr[7]*elf_hdr[8] 且 st_size<=123，随后 execv(argv[1], NULL)。构造 122 字节 ELF32（e_ident[7]=[8]=0、p_paddr=0、PT_LOAD 自映射 0x8048000、入口 0x8048054 放 38B shellcode：setreuid(15005,15005) 后 execve('//bin//sh')），上传到 /tmp/maze4work/tiny，以 /maze/maze4 运行并通过 stdin 喂 cat /etc/maze_pass/maze5; exit，读出 maze5 密码。"
flag_sha256: "ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5"
verification: "主解输出 raw_len=11（10 字节密码+换行），flag_sha256=ef44bee8...；用该密码登录 maze5@maze.labs.overthewire.org:2225 成功（uid=15005 maze5，LOGIN_OK）；明文密码只存本地 gitignored .private/；自检，无独立验证员。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-21T20:31:00+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-overthewire-pwn-maze4-analysis/scripts/build_tiny_elf.py"
reproduction_cmd: "本地 python scripts/build_tiny_elf.py tiny；上传 tiny 到游戏服务器 /tmp/maze4work/tiny；/maze/maze4 /tmp/maze4work/tiny 并在 stdin 输入 cat /etc/maze_pass/maze5; exit"
experience_ids: ["EXP-20261221-overthewire-maze4-tinyelf"]
technique_ids: ["pwn/tiny-elf-file-check-exec-bypass"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Maze level 4（公开 wargame，difficulty 5/10）：分析 setuid maze5 的 /maze/maze4 文件校验逻辑，构造通过校验的极小 ELF 可执行文件并读取 /etc/maze_pass/maze5；仅存所得密码 SHA-256。
- 附件/服务：公开 wargame maze.labs.overthewire.org:2225（SSH maze4）；本轮本地用 Python paramiko 连接公开游戏服务器；仅操作该公开服务器。
- 关键约束：公开授权 wargame；仅连接 maze.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；D4 时间盒 20 分钟；明文密码只放本地 gitignored .private/。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/maze/ ；maze4 凭据来自上一层合法结果。

## 2. 初始思路（在重工具之前）

- 初始判断：maze4 是 setuid maze5 的 i386 ELF，argc==2，argv[1] 为待检查文件路径。读取文件前 0x34 字节：用 e_phoff([0x1c]) lseek 后读取首个 32 字节 program header；要求 p_paddr(偏移0x0c) == 文件字节[7]*字节[8]；要求 stat st_size <= 0x7b(123)；通过后 puts('valid file, executing') 并 execv(argv[1], NULL)。可构造 <=123 字节的极小 ELF：e_ident[7]=e_ident[8]=0 且 p_paddr=0，PT_LOAD 映射自身，entry 指向尾部 shellcode：setreuid(15005,15005) 后 execve('//bin//sh')；运行 `/maze/maze4 /tmp/maze4work/tiny` 并通过 stdin 喂 `cat /etc/maze_pass/maze5; exit`。
- 假设 H1：构造 <=123 字节的 ELF（p_paddr==bytes[7]*bytes[8]==0，PT_LOAD 自映射，入口 shellcode setreuid(15005)+execve('/bin//sh')），经 /maze/maze4 校验后 execv 执行可读取 /etc/maze_pass/maze5
- 第一个最小实验：本地 Python 构造 tiny ELF（<=123B）并上传到游戏服务器 /tmp/maze4work/tiny；用 paramiko exec 运行 `/maze/maze4 /tmp/maze4work/tiny`，stdin 传 `cat /etc/maze_pass/maze5\nexit\n`，捕获 stdout trim 后计算 SHA-256 并登录 maze5 验证。
- 时间预算：20 分钟；`reassess_at`：2026-12-21T19:09:43+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 18:59 | 建会话；通过 paramiko 下载 maze4 并 objdump/readelf 分析 | setuid maze5 i386；校验 p_paddr==byte7*byte8 且 size<=123 后 execv(argv[1],NULL) | 确定构造极小 ELF 方向 | 编写 tiny ELF 生成器 |
| 20:05 | 本地生成 122 字节 ELF，上传 `/tmp/maze4work/tiny` 并运行 | 首次执行被中断；复查文件/上传状态后重跑 | 续跑 | 捕获输出与登录验证 |
| 20:30 | 以 paramiko 执行 `/maze/maze4 /tmp/maze4work/tiny`（stdin: `cat /etc/maze_pass/maze5; exit`） | 输出 11 字节：`secret_len=10`、`flag_sha256=ef44bee8...` | **H1 supported** | 登录 maze5 验证 |
| 20:30 | 用所得密码登录 maze5 | `uid=15005(maze5)`、`LOGIN_OK` | 验证通过，solved（D4） | 归档与沉淀 |

工具级细节在 `tool-log.jsonl`（4 行：本地侦察、构建/上传、执行、登录验证；包含中断恢复记录）。

## 4. 失败与卡点

- 失败分类：无（利用成功）；执行阶段遇到一次工具调用中断，恢复后先检查 `.tmp/maze4_out.bin` 与服务器 `/tmp/maze4work/tiny` 状态再重跑，未重复覆盖历史。
- 现象与证据：raw_len=11、secret_len=10；登录 maze5 成功。
- 损失时间：约 2 分钟（中断恢复）。
- 是否偏离授权/流程：否；仅操作公开 OverTheWire Maze 游戏服务器；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，D4，自检；无独立验证员）
- 解法摘要：构造 122 字节 ELF32（`e_ident[7]=[8]=0`、`p_paddr=0`、单 PT_LOAD RWX 映射自身到 0x8048000、入口 shellcode 做 `setreuid(15005,15005)` + `execve("//bin//sh", ...)`），满足 maze4 的 `p_paddr==byte7*byte8` 与 `st_size<=123` 检查，经 `execv(argv[1], NULL)` 执行后拿 shell 读 `/etc/maze_pass/maze5`。
- 关键路径：`scripts/build_tiny_elf.py`、`artifacts/attempts.md`、`tool-log.jsonl`；本地 raw 二进制 `memory/data/raw/train/pwn/overthewire-maze-4/maze4`（gitignored）。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`（所得 maze5 密码 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：程序输出 11 字节（10 字节密码+换行）；用该密码登录 `maze5` 成功（uid=15005）。
- 独立复现命令：本地运行 `python scripts/build_tiny_elf.py tiny`，上传到游戏服务器 `/tmp/maze4work/tiny`，运行 `/maze/maze4 /tmp/maze4work/tiny` 并在 stdin 输入 `cat /etc/maze_pass/maze5`。
- 复现结果：`reproduced`（确定性）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：遇到“校验 ELF 头部/段表后 execv”的题，可构造极小合法 ELF：用 `e_ident[7]/[8]` 与 `p_paddr` 的等式满足检查（均置 0），只保留一个 PT_LOAD 自映射并用尾部 shellcode 再 execve（setreuid 保持有效权限）。
- 适用条件 / 失效条件：适用于允许自定义可执行文件、无签名验证/无只读挂载的 setuid 场景；若检查 magic/段数/权限更严格或禁用 exec，需要扩展 ELF 字段。
- 关联经验：`EXP-20261221-overthewire-maze4-tinyelf`
- 关联技巧：`pwn/tiny-elf-file-check-exec-bypass`
- 关联失败：无
- 下次最短改进：继续 Maze5+，练习更多 ELF 字段约束与 exec 权限保持。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/build_tiny_elf.py` | 122B ELF 生成器与 shellcode 源码 | 是（无明文密码） |
| `artifacts/attempts.md` | 静态分析、ELF 构造、运行与登录验证 | 是 |
| `tool-log.jsonl` | 4 行 recon/build/attempt/verify | 是 |
| `memory/data/raw/train/pwn/overthewire-maze-4/maze4` | 公开二进制本地副本（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-22 独立验证员复核 — 通过

- 全新上下文独立验证员未读取主解脚本/记录前，自行重做 Maze4，独立计算 `flag_sha256=ef44bee82f9b00bbba0dcc735c425d404a38d6bfe1859e64dea7a31951dd7da5`，与记录一致；独立登录 `maze5` 成功（`uid=15005(maze5)`）。
- 复核原脚本可复现记录哈希；`tool-log.jsonl` 合法、无明文密码泄露；详细报告：`verify-independent.md`。原记录结论未改动；`check_repo.py --strict` PASS。
