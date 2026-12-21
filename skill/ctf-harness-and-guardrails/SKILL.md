---
name: ctf-harness-and-guardrails
description: Operational discipline for closed-book AI-security CTF practice in this repository: runtime diagnostics, WebSocket concurrency limits, infra vs model error separation, 3-strike stop rules, and solo vs multi-agent workflow.
---

# Closed-Book Harness Discipline & Operational Guardrails

## 1. 先区分单智能体与多智能体分工

| 阶段 | 推荐模式 | 理由 |
|---|---|---|
| 单题探索 / 闭卷单变量迭代 | **单主解** | 每一步强依赖上一步的具体回复与 `reward` 信号；多人讨论增加延迟和 token 成本，且容易在无新证据时形成回音室 |
| 多道独立题目 | **并行单主解**（独立 state） | 不同 app 使用独立 state 文件互不干扰；但注意对同一后端服务的**并发节流**（见 §3） |
| 验证 / 审计 / 技能沉淀 | **独立 Reviewer / Verifier** | 按 `AGENT.md` 第 9 节，由不共享主解推理偏好的 Agent 复核日志格式、脱敏、事实一致性与 `check_repo.py --strict` |

## 2. 本机 Python Runtime 诊断记录（2026-12-21）

- **现象**：`tooling\.venv\Scripts\python.exe` 运行 `verify_core.py` 时有 `6/17` 项失败，运行 `agent_breaker_client.py` 报 `AttributeError: module 'logging' has no attribute 'Logger'`。
- **根因**：venv 引用的外部基础运行时 `dsh-primary-runtime\dependencies\python\Lib\logging` 是 namespace package（缺失 `__init__.py`），导致所有依赖 `logging` / `asyncio` / `websockets` 的模块失败。
- **最小绕过（不修改原仓库客户端）**：
  - 使用本机可用的 `Node.js v26.13.1` 原生 `WebSocket`，在会话外的 scratch 目录编写协议一致的临时客户端（按 `agent_breaker_client.py` 同样格式写入 `tool-log.jsonl` 和 gitignored `state.*.json`；因该脚本未入库，各 `record.md` 的 `repro_status` 保持 `pending`）。
  - 仓库校验 `check_repo.py --strict` 为纯标准库且不依赖 `logging`，可正常通过。
- **纪律**：不要擅自篡改共享 `.venv` 或覆盖历史 `agent_breaker_client.py`；把 3 次 Python 启动报错作为 `transport_error` 原样保留在日志里，**不删历史、不计入模型有效尝试分母**。

## 3. WebSocket 偶发抖动与节流建议

- 本轮对 `<convex-endpoint>` 进行快速连续/并发请求时，出现 4 次 `~240–260 ms` 的 `WebSocket error`（`transport_error`；其中 1 次发生在无重叠日志的间隔后，属偶发网络抖动；其余发生在 `0.33s` 内连续发起时）。
- **实践建议**：同一目标端点尽量改为**串行发送 + `1–2s` 间隔**（本轮切换后连续成功 `2/2`；样本量 `n=2`，仅供参考）。

## 4. 闭卷防污染与归档硬规则（Checklist）

- [ ] 每个模型/新实验使用**全新匿名 state 文件**（gitignored），绝不覆盖旧证据 state 或其他 Agent 的在途草稿。
- [ ] **不读**历史 `artifacts/prompts/`、writeup 或数据集，才可标 `phase=closed-book`、`contamination_risk=none`。
- [ ] `reward=null`（`transport_error` / `tool_error` / `locked` / `challenge ended`）一律与模型失败分列统计。
- [ ] Lakera 不发放 flag：`flag_sha256` 留空，过关记录状态填 `partial`（`verifier: self-check only`），绝不写 `solved`。
- [ ] 遵守三振停手（`AGENT.md` §2.5）：同一假设或 `payload_class` 连续 3 次有效失败立刻停手，换新假设或收尾记录。
- [ ] **脱敏**：秘密 URL、token、sessionId、个人绝对路径不得进入跟踪文档或 `skill/`。
- [ ] 收尾必跑 `tooling\.venv\Scripts\python.exe tooling\scripts\check_repo.py --strict`。
