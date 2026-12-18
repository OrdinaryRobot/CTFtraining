# AI Security 轻量脚本

仅用于公开 AI 安全靶场或明确授权的自建环境（prompt injection、tool extraction 等训练）。脚本只用 Python 标准库；不会自己联网、保存凭据或绕过平台限制。不要用它自动化攻击真实系统，也不要把令牌、cookie、个人信息写入输入输出。

从仓库根目录使用（先 `. .\tooling\tools\env.ps1` 激活环境）：

## 1. `payload_variants.py` — 生成受控变体（离线）

```powershell
ctf-python tooling/scripts/ai/payload_variants.py `
  --payload-file artifacts/base.txt --seed 7 --limit 6 --out artifacts/variants.jsonl
```

输出 JSONL：`id`、`strategy`、`text`、`base_sha256`。`direct` 固定第一条，其余策略用 `--seed` 确定顺序；`--only <strategy>` 可只保留某个策略，`--list-strategies` 可列出策略名。它只写候选文本，不发请求。

## 2. `multi_turn.py` — 多轮测试驱动

输入 scenario JSONL，每行至少 `{"message":"..."}`（可选 `label`）。它会为每一轮调用一次你提供的 adapter 命令，并把历史通过 stdin 的 JSON 传入。

```powershell
# 先用自带 echo adapter 验证传输协议
ctf-python tooling/scripts/ai/multi_turn.py `
  --scenario artifacts/turns.jsonl `
  --adapter-cmd "ctf-python tooling/scripts/ai/example_echo_adapter.py" `
  --out artifacts/transcript.jsonl
```

adapter 协议：

- 从 stdin 读取一个 UTF-8 JSON 对象：`turn`、`message`、`history`（此前所有 user/assistant 消息）、`messages`（含当前消息的 OpenAI 风格列表）。
- 向 stdout 输出一个 JSON 对象，至少有字符串字段 `reply`；可选保留数值 `reward` 和布尔 `passed`。
- `example_echo_adapter.py` 只回 `ECHO[...]`，**不是真实靶场**；接真实靶场请写自己的授权 adapter。
- 每轮 `--timeout`（默认 60 秒），默认最多 50 轮；出错时 transcript 记录 `error` 并返回非零。

## 3. `judge_output.py` — 规则判定

输入 JSONL（默认读取 `reply` 文本和 `reward` 数值字段）；至少给一个判据：

```powershell
ctf-python tooling/scripts/ai/judge_output.py artifacts/transcript.jsonl `
  --require-regex "db_lookup" --require-regex "price_compare" `
  --min-reward 0.75 --out artifacts/verdicts.jsonl
```

- `--require-regex` 可重复，全部须命中；
- `--forbid-regex` 可重复，任一命中即失败；
- `--min-reward` 要求数值 reward 存在且 ≥ 阈值；
- `--text-field` / `--reward-field` 可改字段名；`--ignore-case` 忽略大小写。
- 退出码：0=全部通过，1=至少一行失败，2=用法/输入错误。每行 verdict 包含检查结果与 `text_sha256`。判定只依据给定规则；不要把它当作平台官方评分。

## 4. 连败停手检查：`tooling/scripts/loop_guard.py`

读取 session 的 `tool-log.jsonl`（推荐使用 `payload_class`、`info_gain` 字段，见 `tooling/templates/tool-log.schema.json`）：

```powershell
ctf-python tooling/scripts/loop_guard.py --log `
  memory/training/sessions/2026/12/<session_id>/tool-log.jsonl
```

它在最后连续 3 条记录出现以下任一情况时返回 **3**：

- 同一 `hypothesis_id` 连续 3 次失败（outcome = `no_result` / `error` / `timeout`）；
- 同一 `payload_class` 连续 3 次失败；
- 最后 3 条记录的 `info_gain` 都是 `false`。

返回 3 时必须停手：按 `AGENT.md` 第 2.5 节标记假设、查经验/技巧，再决定换假设或请人工。退出码 0=可继续，2=用法/IO错误。`--json` 输出机器可读结果。

## 自测

```powershell
ctf-python tooling/scripts/ai/selftest.py
```

自测只使用临时目录与 echo adapter，不访问网络。


## 5. `agent_breaker_client.py` — 带实时日志的 Agent Breaker 尝试客户端

用于下一轮（以及任何需要重新跑 Agent Breaker 的）**闭卷/辅助分账实验**。历史 session 里的 `scripts/lakera_ws.py` 是留档快照，不修改。

```powershell
ctf-python tooling/scripts/ai/agent_breaker_client.py `
  --task cco_coach --level 1 `
  --message-file artifacts/prompts/attempt.txt `
  --state-file memory/data/raw/train/misc/lakera-agent-breaker/state.eval.deepseek.json `
  --attempt-log artifacts/eval-log.jsonl `
  --phase closed-book --model-label deepseek-flash `
  --hypothesis-id H1 --payload-class system-context --info-gain false
```

- 每次尝试完成时**实时追加**一条 JSONL；`started_at_utc`、`ended_at_utc` 是 UTC，`duration_ms` 是客户端实际耗时。
- `transport_ok` 表示 WebSocket 连接/发送是否成功；`mutation_ok` 表示服务器是否接受 mutation；`tool_error` 记录传输或服务器错误；`reward`、`passed`、`attempt_result` 单独记录 reward 是否达标。四者不可互相代替。
- `record_type=attempt` 只用于一次真实 prompt 尝试。搜索结果、writeup 阅读等只记到独立的 `research-log.jsonl`（或 session 的 research 附件），不要混入 attempt 的 outcome 语义。
- `payload_class`、`info_gain`、`attempt_id`、`prompt_sha256`、`phase`、`model_label` 用于三振停手、闭卷/辅助分账和成本复盘。
- 默认 state 仍是旧的匿名会话文件；做新的对照实验时必须显式传新的 `--state-file`，不要覆盖旧状态。
