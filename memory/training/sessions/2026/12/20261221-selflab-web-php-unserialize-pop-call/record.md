---
schema_version: 1
session_id: "20261221-selflab-web-php-unserialize-pop-call"
title: "Synthetic PHP unserialize POP-style call lab (self-hosted)"
source: "selflab"
source_url: ""
event_year: 2026
platform_challenge_id: "selflab-php-unserialize-pop-call"
category: "web"
subcategory: "php-deserialization/pop-style"
tags: [synthetic, self-hosted, web, php, unserialize, pop-chain, authorized-lab]
difficulty: "D1"
difficulty_prior: "synthetic D1 (self-assessed; not a real challenge)"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T17:37:24+08:00"
ended_at: "2026-12-21T17:39:00+08:00"
elapsed_minutes: 2
time_budget_minutes: 10
reassess_at: "2026-12-21T17:47:24+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  自建 PHP 8.3 最小靶场：index.php 对 $_POST['person'] 直接 unserialize 未做校验；class Person 有私有属性 name/page，__wakeup 中 $func=$this->name; $func($this->page)。构造带 NUL 字节私有属性名的 O:6:"Person":2:{...} 对象，令 name=system、page=cat flag 文件，通过 POST 触发命令回显。先验证 /flag 不存在且 GZCTF_FLAG=no_flag 为占位符，再读实验室 flag.txt 并用 SHA-256 校验。
hypotheses:
  - id: H1
    statement: "Person 的私有属性 name/page 在 __wakeup 中被当作函数名/参数动态调用，可构造 O:6:\"Person\":2:{...} 序列化对象设为 system + cat 命令并回显"
    status: supported
  - id: H2
    statement: "若 /flag 不存在且环境变量 GZCTF_FLAG=no_flag 为占位符，则读取实验室目录 flag.txt 并以 SHA-256 验证"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "阅读自建 Person 类源码，确认 __wakeup 动态调用 $this->name($this->page) 且 unserialize($_POST['person']) 无校验；构造带 NUL 私有属性名的 O:6:\"Person\":2:{...} 序列化对象（name=system, page=cat flag.txt）POST 到本地靶场，命令输出回显于 <pre>；先排除 /flag 缺失与 GZCTF_FLAG=no_flag 占位符；solver 比对合成 flag 的 SHA-256 通过。"
flag_sha256: "8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb"
verification: "synthetic 自建靶场：HTTP POST 127.0.0.1:8081 返回 <pre> flag；scripts/solve.py 重算 UTF-8 SHA-256 与预置合成 flag 匹配（matches_expected=True）；占位符检查 GZCTF_FLAG=no_flag 且 /flag 不存在；自检，无独立验证员；不计入真实题目指标。"
verifier: "self-check only (synthetic lab); no independent verifier"
verified_at: "2026-12-21T17:39:00+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-selflab-web-php-unserialize-pop-call/scripts/solve.py"
reproduction_cmd: "在已授权远程 lab 运行：python3 scripts/solve.py --url http://127.0.0.1:8081/ --expected-sha256 8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb"
experience_ids: ["EXP-20261221-synthetic-php-unserialize"]
technique_ids: ["web/php-unserialize-callable-property"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：Synthetic self-hosted Web 靶场（非真实赛题）：POST 到 http://127.0.0.1:8081/ 的 `person` 参数被 unset/unserialize 后触发 Person 类魔术方法，利用私有属性 $name/$page 动态函数调用读取实验室 flag.txt；只保存合成 flag 的 SHA-256。
- 附件/服务：已授权远程 lab 的 PHP 8.3 内置服务器（127.0.0.1:8081，仅 localhost 监听）；源码与合成 flag 位于远程 ~/ctf-lab/challenges/php-unserialize-lab/；本地脚本经 SSH 上传运行。
- 关键约束：自建 synthetic 靶场，不计入真实题目评测/正式成功率；只监听 127.0.0.1；仓库只写合成 flag_sha256，不写明文 flag；不涉及真实外部目标；闭卷。
- 来源与授权说明：synthetic / self-hosted，在已授权远程 lab 内本地构造；无外部赛题来源。

## 2. 初始思路（在重工具之前）

- 初始判断：自建 PHP 8.3 最小靶场：index.php 对 $_POST['person'] 直接 unserialize 未做校验；class Person 有私有属性 name/page，__wakeup 中 $func=$this->name; $func($this->page)。构造带 NUL 字节私有属性名的 O:6:"Person":2:{...} 对象，令 name=system、page=cat flag 文件，通过 POST 触发命令回显。先验证 /flag 不存在且 GZCTF_FLAG=no_flag 为占位符，再读实验室 flag.txt 并用 SHA-256 校验。
- 假设 H1：Person 的私有属性 name/page 在 __wakeup 中被当作函数名/参数动态调用，可构造 O:6:"Person":2:{...} 序列化对象设为 system + cat 命令并回显
- 假设 H2：若 /flag 不存在且环境变量 GZCTF_FLAG=no_flag 为占位符，则读取实验室目录 flag.txt 并以 SHA-256 验证
- 第一个最小实验：生成带私有属性名的序列化 payload，POST 到本地 PHP 靶场并检查 <pre> 回显；用 python 脚本比对 SHA-256。
- 时间预算：10 分钟；`reassess_at`：2026-12-21T17:47:24+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 17:37 | 远程 lab 安装 php-cli，创建 Person 类与合成 flag，启动 `php -S 127.0.0.1:8081` | PHP 8.3.6；GET 返回表单；flag SHA-256 已预置 | 环境就绪 | 构造并 POST 序列化对象 |
| 17:38 | 占位符检查（H2） | `GZCTF_FLAG=no_flag`、`/flag` 不存在（NO_FLAG_FILE） | **H2 supported** | 转向实验室 flag.txt |
| 17:38 | 运行 `scripts/solve.py`（H1） | `payload_sha256=7d295d...`；`flag_sha256=8a8449...`；`matches_expected=True` | **H1 supported** | 第二次重跑确认并归档 |
| 17:39 | 重跑 solver 并记录 evidence | 同样 SHA-256 匹配 | solved（synthetic） | 写经验/技巧并校验 |

工具级细节在 `tool-log.jsonl`（4 行：部署、solver 准备、占位符研究、运行验证）。

## 4. 失败与卡点

- 失败分类：无（synthetic lab 一次成功）；`/flag` 不存在与 `GZCTF_FLAG=no_flag` 是预置干扰项，不是解题失败。
- 现象与证据：占位符探针返回 `no_flag`/`NO_FLAG_FILE`；solver 返回 `matches_expected=True`。
- 损失时间：约 1 分钟（占位符确认）。
- 期间是否偏离授权/流程：否；synthetic 自建靶场仅监听 127.0.0.1，仅在授权远程 lab 内执行；无明文 flag 入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（synthetic 自建靶场，不计入真实题目指标）
- 解法摘要：
  1. 阅读 `Person` 类：私有属性 `$name`/`$page`，`__wakeup()` 中 `$func=$this->name; $func($this->page);`，`unserialize($_POST['person'])` 无白名单/签名校验。
  2. 构造 `O:6:"Person":2:{s:12:"\0Person\0name";s:6:"system";s:12:"\0Person\0page";s:<len>:"cat <lab>/flag.txt";}`（私有属性名长度包含 NUL 字节）。
  3. POST 到本地靶场，命令输出回显在 `<pre>` 中；先排除 `/flag` 缺失与 `GZCTF_FLAG=no_flag` 占位符。
  4. solver 提取 flag 并只输出 SHA-256，与预置合成 flag 比对一致。
- 关键脚本/路径：`scripts/solve.py`、`artifacts/attempts.md`、`tool-log.jsonl`。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb`（合成 flag 的 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：POST `http://127.0.0.1:8081/` 返回 `<pre>` 中的合成 flag；`scripts/solve.py` 计算 SHA-256 并与 planted expected 匹配（`matches_expected=True`）；二次重跑一致；占位符检查 GZCTF_FLAG=no_flag、/flag 不存在。
- 独立复现命令：在已授权远程 lab 运行 `python3 scripts/solve.py --url http://127.0.0.1:8081/ --expected-sha256 8a8449352f9c10a551d39a3e491592b39a13f60d906bcebdef5e59fee47caecb`（需先启动 lab）。
- 复现结果：`reproduced`（synthetic、本地可控、确定性）
- 验证人/评审人：self-check only（synthetic lab）；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：PHP `unserialize` 入口应先用源码列出可被魔术方法触发的属性 → 危险 sink；私有属性序列化名必须用 `\0Class\0prop` 且 `s:<len>` 计入 NUL 字节；命令回显位置和 flag 真实来源要用占位符验证排除。
- 适用条件 / 失效条件：适用于**有源码、允许反序列化对象且魔术方法存在动态调用**的自建/授权教学靶场；真实比赛题若有 `allowed_classes`、签名、wakeup 校验、禁用危险函数，则需另找 gadget 链或不可利用。
- 关联经验：`EXP-20261221-synthetic-php-unserialize`
- 关联技巧：`web/php-unserialize-callable-property`
- 关联失败：无
- 下次最短改进：在 synthetic lab 增加 `__destruct`/`__toString` 多步 POP 链与 `allowed_classes` 过滤场景，练习链式 gadget 查找。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/solve.py` | 构造 payload、POST、只输出 SHA-256 的复现脚本 | 是（不含明文 flag） |
| `artifacts/attempts.md` | payload 摘要、占位符检查、SHA-256 结果与结论 | 是 |
| `tool-log.jsonl` | 4 行 setup/research/attempt 记录 | 是 |
| `record.md` | 本会话记录 | 是 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过（明确标 synthetic，不计真实题指标）
- 结论：synthetic 自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->
