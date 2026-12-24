---
schema_version: 1
session_id: "20261222-overthewire-misc-utumno0-execute-only-memory-dump"
title: "OverTheWire Utumno level 0: execute-only binary memory dump"
source: "overthewire"
source_url: "https://overthewire.org/wargames/utumno/"
event_year: 2026
platform_challenge_id: "utumno0"
category: "misc"
subcategory: "execute-only-memory-dump"
tags: [overthewire, utumno, reverse, execute-only, ld-preload, memory-dump, linux]
difficulty: "D2"
difficulty_prior: "OverTheWire Utumno overall difficulty 4/10; level 0 is an execute-only read trick"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-22T11:25:46+08:00"
ended_at: "2026-12-22T11:28:00+08:00"
elapsed_minutes: 3
time_budget_minutes: 15
reassess_at: "2026-12-22T11:40:46+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  /utumno/utumno0 是 mode 0110 (---x--x---) execute-only 的 32 位 ELF，不能读/cp；运行时仅 puts('Read me! :P')，不读 stdin/argv。思路：用 LD_PRELOAD 在非 setuid 的 utumno0 进程加载自定义构造函数，直接 write 自身已映射的 0x08048000..0x0804c000 内存到 /tmp 文件，再从 dump 里提取 .rodata 中的 password 字符串。
hypotheses:
  - id: H1
    statement: "LD_PRELOAD 构造函数运行在 utumno0 进程中，可直接 write 0x08048000 起 0x4000 字节内存镜像到 /tmp，从 dump 的 .rodata 提取 password 并登录 utumno1"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "utumno0 为 execute-only 32 位 ELF；用 LD_PRELOAD 构造函数在进程内直接把已映射的 0x08048000..0x0804c000 镜像 write 到 /tmp/ut0_dump.bin，strings 提取 .rodata 中的 password 字符串，得到 utumno1 凭据。"
flag_sha256: "264d2d71df66ac361df74f21819aaa7f4bea340ccd83d582684e61a89bcf53c4"
verification: "LD_PRELOAD dump 得到 16384 字节镜像，strings 找到 password；提取 secret_len=10，flag_sha256=264d2d71...；用该密码登录 utumno1@utumno.labs.overthewire.org:2227 成功（uid=16001 utumno1，LOGIN_OK）；明文只存本地 gitignored .private/；自检，无独立验证员。"
verifier: "self-check only (lead); no independent verifier"
verified_at: "2026-12-22T11:28:00+08:00"
exploit_script: "memory/training/sessions/2026/12/20261222-overthewire-misc-utumno0-execute-only-memory-dump/scripts/dump_utumno0.c"
reproduction_cmd: "在已授权远程/游戏服务器：gcc -m32 -shared -fPIC scripts/dump_utumno0.c -o /tmp/dump0pre.so；LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null；strings /tmp/ut0_dump.bin | grep password"
experience_ids: ["EXP-20261222-overthewire-utumno0-execute-only"]
technique_ids: ["misc/execute-only-binary-memory-dump-ld-preload"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：OverTheWire Utumno level 0（公开 wargame，overall difficulty 4/10）：绕过 execute-only 权限读取 /utumno/utumno0 的密码字符串，得到 utumno1 凭据；仅存所得密码 SHA-256。
- 附件/服务：公开 wargame utumno.labs.overthewire.org:2227（SSH utumno0/utumno0）；脚本在游戏服务器本地编译并运行。
- 关键约束：公开授权 wargame；仅连接 utumno.labs.overthewire.org；不攻击其他主机；不存明文密码/flag 到 Git；同 payload_class 失败 3 次停手。
- 来源与授权说明：OverTheWire 公开 wargame https://overthewire.org/wargames/utumno/ ；起始凭据为官方公开 utumno0/utumno0。

## 2. 初始思路（在重工具之前）

- 初始判断：/utumno/utumno0 是 mode 0110 (---x--x---) execute-only 的 32 位 ELF，不能读/cp；运行时仅 puts('Read me! :P')，不读 stdin/argv。思路：用 LD_PRELOAD 在非 setuid 的 utumno0 进程加载自定义构造函数，直接 write 自身已映射的 0x08048000..0x0804c000 内存到 /tmp 文件，再从 dump 里提取 .rodata 中的 password 字符串。
- 假设 H1：LD_PRELOAD 构造函数运行在 utumno0 进程中，可直接 write 0x08048000 起 0x4000 字节内存镜像到 /tmp，从 dump 的 .rodata 提取 password 并登录 utumno1
- 第一个最小实验：在游戏服务器 /tmp 编译 32 位共享库 dump0pre.so，构造函数 open/write 0x08048000..0x0804c000；LD_PRELOAD 运行 /utumno/utumno0 后 strings dump 找 password，验证登录 utumno1。
- 时间预算：15 分钟；`reassess_at`：2026-12-22T11:40:46+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 11:25 | 建会话；探测 /utumno/utumno0 权限/行为 | execute-only 32 位 ELF，不能读/cp；运行只打印 'Read me! :P'；strace 仅 write 12 字节；`utumno0_hard` 为 setuid utumno1 版本 | 确定需绕过读权限 | 尝试 LD_PRELOAD 内存 dump |
| 11:26 | 编译 32 位 LD_PRELOAD 构造函数，直接 write 0x08048000 起 0x4000 字节到 /tmp | dump 16384 字节；strings 发现 .rodata 中 `password: <redacted>` 字段 | **H1 supported** | 提取密码并验证 |
| 11:27 | 保存本地 gitignored `.private/overthewire-utumno1.txt`，计算 SHA-256，登录 utumno1 | secret_len=10，`flag_sha256=264d2d71...`；`uid=16001(utumno1)`、`LOGIN_OK` | 验证通过，solved（D2） | 归档沉淀 |

工具级细节在 `tool-log.jsonl`（需补3行记录）。

## 4. 失败与卡点

- 失败分类：无最终失败；前期尝试用 `/proc/self/mem` 在构造函数内读取时 dump 0 字节，后改为直接从固定映射地址 `(void*)0x08048000` write 成功；另 `ptrace` 包装读取因保护/时机失败（未影响最终解法）。
- 现象与证据：dump 16384 字节，strings 有 `password:`；登录 utumno1 成功。
- 损失时间：约 2 分钟。
- 是否偏离授权/流程：否；仅公开 OverTheWire Utumno 游戏服务器；明文密码未入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（公开 wargame，D2，自检；无独立验证员）
- 解法摘要：用非 setuid 的 `/utumno/utumno0` 与 `LD_PRELOAD` 构造函数，在进程内直接 write 已映射的 0x08048000..0x0804c000 镜像到 /tmp/ut0_dump.bin；strings 提取 `.rodata` 中的隐藏 password；验证登录 utumno1。
- 关键路径：`scripts/dump_utumno0.c`、`artifacts/attempts.md`、`tool-log.jsonl`。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`264d2d71df66ac361df74f21819aaa7f4bea340ccd83d582684e61a89bcf53c4`（所得 utumno1 密码 UTF-8 SHA-256；明文只存本地 gitignored `.private/`）。
- 验证方式与结果：dump 大小 16384、strings 找到 password；登录 `utumno1@utumno.labs.overthewire.org:2227` 成功（`uid=16001(utumno1)`）。
- 独立复现命令：在游戏服务器 `gcc -m32 -shared -fPIC scripts/dump_utumno0.c -o /tmp/dump0pre.so; LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null; strings /tmp/ut0_dump.bin | grep password`。
- 复现结果：`reproduced`（确定性，一次成功）
- 验证人/评审人：self-check only (lead)；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：execute-only 且非 setuid 的程序可借 `LD_PRELOAD` 构造函数读取自身内存；非 PIE 32 位基址 0x08048000 直接 write 即可，PIE 可在构造函数解析 `/proc/self/maps`；不要对 setuid program 使用 LD_PRELOAD（会被忽略）。
- 适用条件 / 失效条件：适用于可执行但不可读、非 setuid 的环境；setuid/静态链接/禁止注入时失效。
- 关联经验：`EXP-20261222-overthewire-utumno0-execute-only`
- 关联技巧：`misc/execute-only-binary-memory-dump-ld-preload`
- 关联失败：无
- 下次最短改进：继续 Utumno1+，练习 setuid/内存利用。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/dump_utumno0.c` | LD_PRELOAD 内存 dump 构造函数 | 是 |
| `artifacts/attempts.md` | 权限分析、dump 与登录验证说明 | 是 |
| `tool-log.jsonl` | setup/exploit/verify 记录 | 是 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过
- 结论：自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->
