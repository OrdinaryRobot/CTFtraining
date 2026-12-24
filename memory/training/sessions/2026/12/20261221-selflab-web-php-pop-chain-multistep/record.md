---
schema_version: 1
session_id: "20261221-selflab-web-php-pop-chain-multistep"
title: "Synthetic PHP multi-step POP chain lab (self-hosted)"
source: "selflab"
source_url: ""
event_year: 2026
platform_challenge_id: "selflab-php-pop-chain-multistep"
category: "web"
subcategory: "php-deserialization/pop-chain"
tags: [synthetic, self-hosted, web, php, unserialize, pop-chain, gadget-chain, authorized-lab]
difficulty: "D2"
difficulty_prior: "synthetic D2 (self-assessed; not a real challenge)"
split: "train"
execution_mode: "fast"  # fast（日常默认）| full（高价值题/复赛模拟/正式入库）
status: "solved"
started_at: "2026-12-21T17:54:25+08:00"
ended_at: "2026-12-21T17:55:07+08:00"
elapsed_minutes: 2
time_budget_minutes: 10
reassess_at: "2026-12-21T18:04:25+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "deepseek-harness"
temperature: null
token_budget: null
initial_idea: |
  在既有 synthetic PHP 靶场增加多步 POP 链：入口 POST cache 到 unset/unserialize；Cache::__destruct 调 engine->render；TemplateEngine::render 字符串拼接 $this->template 触发 FileReader::__toString；FileReader 读 filename。构造嵌套 O:5 Cache -> O:14 TemplateEngine -> O:10 FileReader 对象读取 flag2.txt。另建 safe.php 用 allowed_classes=[Cache,TemplateEngine] 测试边界。
hypotheses:
  - id: H1
    statement: "构造嵌套序列化对象 Cache.engine=TemplateEngine、TemplateEngine.template=FileReader、FileReader.filename=flag2.txt，可在 __destruct 链中读取合成 flag 并回显"
    status: supported
  - id: H2
    statement: "safe.php 使用 allowed_classes 排除 FileReader 后，链在字符串转换处中断，无法读取 flag"
    status: supported
tools_used: ["ctf-python", "agent_breaker_client.py", "PowerShell"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: []
final_solution: "阅读源码构造三层嵌套序列化对象：Cache(engine=TemplateEngine(template=FileReader(filename=flag2.txt)))。POST / 后 __destruct → render → __toString → file_get_contents 回显合成 flag；solver 比对 SHA-256 通过。safe.php 使用 allowed_classes 仅允许 Cache/TemplateEngine，FileReader 变 __PHP_Incomplete_Class 导致 500/无 flag，验证边界。"
flag_sha256: "05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4"
verification: "synthetic 自建靶场：POST 127.0.0.1:8082/ 返回 flag，solver 计算 UTF-8 SHA-256=05606675... 与预置匹配（matches_expected=True）；safe.php 返回 HTTP 500、NO_FLAG_IN_RESPONSE；自检，无独立验证员；不计入真实题目指标。"
verifier: "self-check only (synthetic lab); no independent verifier"
verified_at: "2026-12-21T17:55:07+08:00"
exploit_script: "memory/training/sessions/2026/12/20261221-selflab-web-php-pop-chain-multistep/scripts/solve.py"
reproduction_cmd: "在已授权远程 lab 运行：python3 scripts/solve.py --url http://127.0.0.1:8082/ --expected-sha256 05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4"
experience_ids: ["EXP-20261221-synthetic-php-pop-chain"]
technique_ids: ["web/php-pop-chain-nested-gadgets", "web/php-unserialize-callable-property"]
failure_ids: []
repro_status: "reproduced"
reviewed_by: ""
---
## 1. 题面与输入（脱敏摘要）

- 题面/目标：Synthetic self-hosted Web 靶场（非真实赛题）：POST 到 http://127.0.0.1:8082/ 的 cache 参数，构造多步 POP 链读取实验室 flag2.txt 并回显，只保存合成 flag 的 SHA-256；对比 safe.php 的 allowed_classes 边界。
- 附件/服务：已授权远程 lab 的 PHP 8.3 内置服务器（127.0.0.1:8082，仅 localhost 监听）；源码与合成 flag 位于远程 ~/ctf-lab/challenges/php-pop-chain-lab/。
- 关键约束：synthetic 自建靶场，不计入真实题目/正式成功率；只监听 127.0.0.1；仅存合成 flag 的 SHA-256；闭卷；仅授权环境。
- 来源与授权说明：synthetic / self-hosted，在已授权远程 lab 内本地构造；无外部赛题来源。

## 2. 初始思路（在重工具之前）

- 初始判断：在既有 synthetic PHP 靶场增加多步 POP 链：入口 POST cache 到 unset/unserialize；Cache::__destruct 调 engine->render；TemplateEngine::render 字符串拼接 $this->template 触发 FileReader::__toString；FileReader 读 filename。构造嵌套 O:5 Cache -> O:14 TemplateEngine -> O:10 FileReader 对象读取 flag2.txt。另建 safe.php 用 allowed_classes=[Cache,TemplateEngine] 测试边界。
- 假设 H1：构造嵌套序列化对象 Cache.engine=TemplateEngine、TemplateEngine.template=FileReader、FileReader.filename=flag2.txt，可在 __destruct 链中读取合成 flag 并回显
- 假设 H2：safe.php 使用 allowed_classes 排除 FileReader 后，链在字符串转换处中断，无法读取 flag
- 第一个最小实验：生成嵌套序列化 payload，POST 主端点并检查 echoed flag；再用同一 payload POST safe.php 观察边界。
- 时间预算：10 分钟；`reassess_at`：2026-12-21T18:04:25+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 17:54 | 在授权远程 lab 创建多步 POP 靶场（index.php/safe.php/flag2.txt）并建 session | GET 两个端点正常；flag2 SHA-256 预置 | 环境就绪 | 构造嵌套序列化 payload |
| 17:55 | 运行 `scripts/solve.py` POST 主端点 `/`（H1） | `http_status=200`；`payload_sha256=578752...`；`flag_sha256=056066...`；`matches_expected=True` | **H1 supported** | 测试 safe.php 边界（H2） |
| 17:55 | 同一 payload POST `/safe.php`（H2） | `http_status=500`；`NO_FLAG_IN_RESPONSE` | **H2 supported**（allowed_classes 阻止链） | 记录并沉淀 |

工具级细节在 `tool-log.jsonl`（4 行：部署、solver 准备、主端点解题、边界验证）。

## 4. 失败与卡点

- 失败分类：无（主端点一次成功）；safe.php 的 500/无 flag 是**预期的防护边界对照**，不是解题失败。
- 现象与证据：`safe.php` 用 `allowed_classes => ['Cache','TemplateEngine']`，`FileReader` 被反序列化为 `__PHP_Incomplete_Class`，拼接时异常；HTTP 500、无 flag。
- 损失时间：0。
- 期间是否偏离授权/流程：否；synthetic 自建靶场，仅监听 127.0.0.1，全在授权远程 lab 内执行；无明文 flag 入库。

## 5. 最终解法 / 未解原因

- 状态：`solved`（synthetic 自建靶场，不计入真实题目指标）
- 解法摘要：
  1. 读源码找 gadget 链：`Cache::__destruct()` → `$this->engine->render()`（TemplateEngine）→ 字符串拼接 `$this->template` 触发 `FileReader::__toString()` → `file_get_contents($this->filename)`；
  2. 构造三层嵌套序列化对象，私有属性名带 `\0Class\0prop` 且长度计入 NUL 字节：
     `O:5:"Cache":1:{...O:14:"TemplateEngine":1:{...O:10:"FileReader":1:{...}}}`；
  3. POST `cache=<payload>` 到 `/`，`__destruct` 在请求结束自动触发，flag 输出在 `<div class='rendered'>`；
  4. solver 只输出 SHA-256 并与预置值比对；对 `/safe.php` 验证 `allowed_classes` 防护边界。
- 关键脚本/路径：`scripts/solve.py`、`artifacts/attempts.md`、`tool-log.jsonl`。
- 如果未解：不适用。

## 6. 验证与复现

- `flag_sha256`：`05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`（合成 flag 的 UTF-8 SHA-256；明文不入库）。
- 验证方式与结果：POST `127.0.0.1:8082/` 返回 flag；solver 计算 SHA-256 匹配预置（`matches_expected=True`）；safe.php 500/无 flag 确认边界。
- 独立复现命令：在已授权远程 lab 运行 `python3 scripts/solve.py --url http://127.0.0.1:8082/ --expected-sha256 05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`（需先启动 lab）。
- 复现结果：`reproduced`（synthetic、本地可控、确定性）
- 验证人/评审人：self-check only（synthetic lab）；无独立验证员

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：多步 POP 链构造时按调用顺序反向组装对象：先确定 `__toString`/`__call` 等末端 gadget，再包一层中间调用者，最后放入 `__destruct` 入口；每个私有属性名都要按 `\0Class\0prop` 计算长度；`unserialize` 的 `allowed_classes` 会直接切断不在白名单中的末端类。
- 适用条件 / 失效条件：适用于有源码且类可自动加载的自建/授权靶场；有 `allowed_classes`、签名、`__wakeup` 校验或禁用文件函数时失效。
- 关联经验：`EXP-20261221-synthetic-php-pop-chain`
- 关联技巧：`web/php-pop-chain-nested-gadgets`、`web/php-unserialize-callable-property`
- 关联失败：无
- 下次最短改进：加入 `__call`/`__invoke` 或 `phar://` 触发场景，并练习从反编译源码自动搜索 magic method 调用图。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/solve.py` | 构造三层嵌套 POP payload、POST、只输出 SHA-256 | 是（不含明文 flag） |
| `artifacts/attempts.md` | 主端点与 safe.php 边界证据、payload/flag 哈希 | 是 |
| `tool-log.jsonl` | 4 行部署/准备/主解/边界记录 | 是 |
| `record.md` | 本会话记录 | 是 |

## 9. 评审记录

- Reviewer：self-check（lead）；无独立验证员
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史 — 通过（明确标 synthetic，不计真实题指标）
- 结论：synthetic 自检通过，待复核

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->
