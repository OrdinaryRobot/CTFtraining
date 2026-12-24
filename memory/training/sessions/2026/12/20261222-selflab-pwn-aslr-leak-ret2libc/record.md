---
schema_version: 1
session_id: "20261222-selflab-pwn-aslr-leak-ret2libc"
title: "Synthetic ASLR leak + ret2libc lab (self-hosted)"
source: "selflab"
source_url: ""
event_year: 2026
platform_challenge_id: "selflab-aslr-leak-ret2libc"
category: "pwn"
subcategory: "aslr/format-string-leak-ret2libc"
tags: [synthetic, self-hosted, pwn, aslr, format-string, leak, ret2libc, amd64]
difficulty: "D3"
difficulty_prior: "synthetic D3 (self-assessed; ASLR enabled on remote lab)"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-22T11:00:45+08:00"
ended_at: "2026-12-22T11:02:00+08:00"
elapsed_minutes: 2
time_budget_minutes: 20
reassess_at: "2026-12-22T11:20:00+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  在远程 lab 自建 64 位非 PIE 二进制 aslr_lab：先 fgets 读 128 字节后 printf(buf) 存在格式串泄漏，再 read(0,buf,256) 栈溢出；无 canary、NX 开、Partial RELRO、ASLR=2。用 %23$p 泄漏 libc 返回地址（offset 0x2a1ca），算 libc base 与 system、pop rdi/ret gadget，再 overflow 136 字节 ROP 调 system(CMD) 读取实验室合成 flag。
hypotheses:
  - id: H1
    statement: "使用 %23$p 泄漏 libc 地址并计算 libc base 后，利用 read 栈溢出 ROP 调 system(CMD) 可绕过 ASLR 读取合成 flag"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "在 ASLR=2 的远程 lab 自建 64 位 aslr_lab：先用 printf(buf) 格式串的 %23$p 泄漏 libc 地址并计算 libc base（偏移 0x2a1ca），再用 read(0,buf,256) 栈溢出（buf 128B，返回偏移 0x88）构造 ret + pop rdi + CMD + system 的 ret2libc ROP，绕过 ASLR 读取合成 flag；solver 比对 SHA-256。"
flag_sha256: "905a54590d76e22be040fb0592e50a0d5c968bf7e49f06a65b027717663999cc"
verification: "synthetic 自建靶场：pwntools process 运行 aslr_lab，leak=0x75f90e02a1ca → libc_base=0x75f90e000000；flag 提取 SHA-256=905a5459... 与预置一致（matches_expected=True）；自检，无独立验证员；不计入真实题指标。"
verifier: "self-check only (synthetic lab); no independent verifier"
verified_at: "2026-12-22T11:02:00+08:00"
exploit_script: "memory/training/sessions/2026/12/20261222-selflab-pwn-aslr-leak-ret2libc/scripts/exploit_aslr_lab.py"
reproduction_cmd: "在已授权远程 lab 运行：cd ~/ctf-lab/challenges/aslr-lab && TERM=xterm /srv/ctf-collab/venv/bin/python - < scripts/exploit_aslr_lab.py"
experience_ids: ["EXP-20261222-selflab-aslr-leak-ret2libc"]
technique_ids: ["pwn/aslr-format-leak-ret2libc-amd64"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：Synthetic self-hosted 64 位 pwn 练习（非真实赛题）：ASLR 开启，先格式串泄漏 libc 再用栈溢出 ret2libc 读取实验室合成 flag.txt；仅存合成 flag SHA-256。
- 附件/服务：已授权远程 lab（ASLR=2）本地运行 aslr_lab 进程（无网络暴露）；源码/二进制/flag 在 ~/ctf-lab/challenges/aslr-lab/；解题用远程 lab 的 pwntools。
- 关键约束：synthetic 自建靶场，不计入真实题目指标；只在本机运行；仓库只保存合成 flag SHA-256，不存明文；闭卷。
- 来源与授权说明：synthetic / self-hosted，在已授权远程 lab 内构造；无外部赛题来源。

## 2. 初始思路（在重工具之前）

- 初始判断：在远程 lab 自建 64 位非 PIE 二进制 aslr_lab：先 fgets 读 128 字节后 printf(buf) 存在格式串泄漏，再 read(0,buf,256) 栈溢出；无 canary、NX 开、Partial RELRO、ASLR=2。用 %23$p 泄漏 libc 返回地址（offset 0x2a1ca），算 libc base 与 system、pop rdi/ret gadget，再 overflow 136 字节 ROP 调 system(CMD) 读取实验室合成 flag。
- 假设 H1：使用 %23$p 泄漏 libc 地址并计算 libc base 后，利用 read 栈溢出 ROP 调 system(CMD) 可绕过 ASLR 读取合成 flag
- 第一个最小实验：用 pwntools process('./aslr_lab') 发送 %23$p 泄漏 libc 基址，再发送 136 字节 padding + ROP(pop rdi; CMD; system) 读取输出并比对 SHA-256。
- 时间预算：20 分钟；`reassess_at`：2026-12-22T11:20:00+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 10:59 | 在远程 lab 创建 aslr_lab.c/aslr_lab/flag.txt；检查保护与 ASLR | 64 位 non-PIE、无 canary、NX 开、Partial RELRO、ASLR=2；`%23$p` 稳定泄漏 libc+0x2a1ca；buf 在 rbp-0x80，ret 偏移 0x88 | 设计 leak+ret2libc 路线 | 编写 solver |
| 11:01 | 首次运行 solver | pwntools `ROP(libc)` 报 pack 32 位错误（未设置 `context.arch='amd64'`） | 环境/脚本配置问题 | 设置 context.arch 后重跑 |
| 11:01 | 重跑 `scripts/exploit_aslr_lab.py` | `leak=0x75f90e02a1ca`、`libc_base=0x75f90e000000`；`flag_sha256=905a5459...`；`matches_expected=True` | **H1 supported** | 归档沉淀 |

工具级细节在 `tool-log.jsonl`（2 行：lab 创建/探测、exploit）。

## 4. 失败与卡点

- 失败分类：无最终失败；首次脚本因 pwntools 默认 `context.arch` 非 amd64 导致 `ROP(libc)` 打包 64 位地址报错，设置 `context.arch="amd64"` 修复。
- 现象与证据：修复后一次成功，hash 与预置合成 flag 匹配。
- 损失时间：约 1 分钟。
- 是否偏离授权/流程：否；仅授权远程 lab 内本地进程运行；无明文 flag 入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（synthetic 自建靶场，不计入真实题目指标）
- 解法摘要：`%23$p` 泄漏 libc 返回地址（固定偏移 0x2a1ca）→ libc base → `system`/`ret`/`pop rdi; ret`；136 字节 overflow 后 ROP 调 `system(CMD)` 读取合成 flag。
- 关键路径：`scripts/exploit_aslr_lab.py`、`scripts/aslr_lab.c`、`artifacts/attempts.md`、`tool-log.jsonl`。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`905a54590d76e22be040fb0592e50a0d5c968bf7e49f06a65b027717663999cc`（合成 flag；明文不入库，保留在远程 lab）。
- 验证方式与结果：solver 输出 `flag_sha256=905a5459...`、`matches_expected=True`。
- 独立复现命令：在已授权远程 lab 运行 `cd ~/ctf-lab/challenges/aslr-lab && TERM=xterm /srv/ctf-collab/venv/bin/python - < scripts/exploit_aslr_lab.py`。
- 复现结果：`reproduced`（本地可控、确定性，ASLR 由每次运行不同泄漏计算）
- 验证人/评审人：self-check only（synthetic lab）；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：ASLR 开启时先找格式串/指针泄漏得到 libc base，再用 libc 内 `system` 与 `pop rdi; ret` 完成 ret2libc；注意 pwntools 64 位需先设置 `context.arch='amd64'`；栈对齐需加 `ret` gadget。
- 适用条件 / 失效条件：适用于无 canary、可栈溢出、ASLR 下可泄漏 libc 的二进制；若需要栈地址（如传入栈上字符串）或 Full RELRO/PIE 需额外泄漏/绕过。
- 关联经验：`EXP-20261222-selflab-aslr-leak-ret2libc`
- 关联技巧：`pwn/aslr-format-leak-ret2libc-amd64`
- 关联失败：无
- 下次最短改进：练习 PIE 下的地址泄漏（泄漏代码段或栈地址）与 `__libc_csu_init`/SROP 链。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/aslr_lab.c` | synthetic 靶场源码 | 是 |
| `scripts/exploit_aslr_lab.py` | 泄漏 + ret2libc 脚本（只打印 SHA-256） | 是（无明文 flag） |
| `artifacts/attempts.md` | 泄漏偏移、ROP、结果与局限 | 是 |
| `tool-log.jsonl` | 2 行 setup/attempt | 是 |
| `memory/data/raw/train/pwn/selflab-aslr-leak-ret2libc/aslr_lab` | 公开自建二进制本地副本（gitignored） | 本地不入库 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过（明确标 synthetic）
- 结论：synthetic 自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->
