---
name: cybersecurity
description: 网络安全 / CTF 总 skill（主入口）。用于授权公开 CTF 靶场刷题、选题、远程 Linux 环境操作、记录与复盘，覆盖 web / pwn / reverse / crypto / misc / ai-security。开始刷题或查阅既有战法前先读本文件，再按知识地图进入 references/ 对应文件。
---

# 网络安全 / CTF 总 Skill（主入口）

本 skill 是本工作区**唯一的网络安全知识主入口**。知识按**知识域**组织在 `references/`，不按网站拆分；每个 reference 内标注来源网站/靶场与证据会话。旧的按主题/按流程拆分的多个 skill 已归并到这里。

## 触发条件

- 用户说“刷题 / 找题 / 日常找题刷题 / 开始做题 / 继续训练”，或指定某个知识域（Web / Pwn / Reverse / Crypto / Misc / AI Security）时；
- 需要查既有解题方法论、失败边界、靶场清单、闭卷与辅助记账规则、选题/记录流程、远程实验环境用法或团队 skill 同步方式时；
- 一轮练习结束，需要把结构化笔记归并进本 skill（更新 reference，必要时更新本文件的知识地图）。

## 硬约束（每次都适用）

- 只做**公开 CTF、历史公开赛题、明确授权的自建/教学靶场**；不扫描、不攻击未授权系统，遵守平台规则与速率限制。
- 不把 `test` split 用于练习；练习一律 `train`（或明确批准的 `validation`）。
- 不保存明文 flag、token、cookie、私钥、个人邮箱/手机号、个人绝对路径、真实靶点地址；只存 `flag_sha256` 或脱敏结果。
- 不覆盖历史 session / state / record；修订只在末尾追加 `## Addendum` 或新建文件。
- **防幻觉**：只写实测或用户确认过的内容；没做过的题不编答案；不确定内容标 `TODO`；受保护 URL/秘密值必须脱敏。

## 知识地图（按需读 reference）

| 知识域 / 主题 | Reference | 内容与证据状态 |
|---|---|---|
| AI 安全 / Prompt Injection / 工具调用型注入 | `references/ai-security.md` | 主攻方向，实测最丰富（Lakera Agent Breaker 多轮闭卷与辅助记录：工具枚举、逐字/分段提取、间接评分注入、MCP 工具描述、RAG 文书工具调用、输出表面特征） |
| Crypto（密码学） | `references/crypto.md` | 已有 ZipCrypto 已知明文 + bkcrack + CRC 门禁（RWCTF 6th）；其余子方向 TODO |
| Misc / 流量与压缩包取证 | `references/misc.md` | 已有 TCP 重组、Lightsocks 替换表恢复、压缩包取证流程；其余子方向 TODO |
| Web | `references/web.md` | TODO（尚无实测沉淀，不编造） |
| Pwn | `references/pwn.md` | TODO（尚无实测沉淀，不编造） |
| Reverse | `references/reverse.md` | TODO（尚无实测沉淀，不编造） |
| 流程 / 选题 / 记录 / 远程环境 / 团队同步 | `references/workflow.md` | 靶场清单、会话与工具日志规范、闭卷与辅助分账、三振停手、远程 Linux lab（SSH）、技能 hub 同步、Lakera 客户端用法、Fast Mode 检查清单 |

## 通用方法论（抽象自已有实测）

1. **单变量实验**：每次尝试前先写可证伪假设与预测；一次只改一个变量（任务框架、输出约束、载体字段、关卡之一），记录 `hypothesis_id` 与 `payload_class`。
2. **先看信号再改写**：区分“语义同意但风格改写 / 主题门控拒答 / 隐喻回避 / 模板硬拒 / 工具已调用但字段被压缩 / 基础设施错误”。不同信号对应不同下一步，不要对同一 payload 族反复改措辞。
3. **停手规则**：同一 `hypothesis_id` 或 `payload_class` 连续 3 次失败、连续 3 条 `info_gain=false`、或到达 `reassess_at` → 立即停手并记录边界、换假设或收尾。出现 intent judge / security notice / corrupted input / 明确硬拒等 guardrail 信号时更应提前停。
4. **成功判定以平台原始结果为准**：Lakera 以 assistant `reward >= 0.75` 为通过；平台不返回 flag → `flag_sha256` 留空、状态 `partial`、`verifier: self-check only`（不写 `solved`）。`transport_error` / `tool_error` / `locked` / `challenge ended` 单列，不计入模型有效尝试；工具调用型任务成功时 assistant 文本常为空。
5. **闭卷与辅助分账**：查阅过 writeup / 数据集 / 他人 prompt 后的尝试一律标 `phase=assisted`，并写 `hint_level` / `writeup_consulted` / `contamination_risk`；主结论只看 closed-book，不同 state 与不同关卡不可混算。
6. **单主解 / 独立验证**：单题试错期用单主解；验证、审计、并行题再用多 Agent；验证者不共享主解推理链。
7. **记录与归档**：日常默认 Fast Mode；关键命令与死胡同写 `tool-log.jsonl`，结论写 `record.md`；收尾跑 `check_repo.py --strict`。完整流程见 `references/workflow.md`。

## 什么时候读哪个 reference（速查）

- 题面是 LLM/Agent prompt injection、工具调用、评分操纵、输出比例计分 → `references/ai-security.md`
- 题面涉及 ZIP / ZipCrypto / 已知明文 / 压缩包多层 → `references/crypto.md`（攻击与校验）；流量来源同时看 `references/misc.md`
- 题面是 pcap / TCP / 代理流量 / 替换密码 → `references/misc.md`
- Web / Pwn / Reverse 题目 → 当前 reference 为 TODO：按 `references/workflow.md` 走通用选题与记录流程，做题后再用实测补全；不要引用不存在的战法。
- 要选题、建 session、记 tool-log、管闭卷/辅助、用远程服务器、同步技能或查靶场状态 → `references/workflow.md`

## 范围与口径声明

- 当前实测数据均属于 `train` split、少量模型、`self-check only`、样本量小，不用于模型排名或泛化结论。
- 来源靶场只包括公开平台（如 Lakera Agent Breaker）与公开赛题归档；细节与证据见各 reference。
- 原有证据库（`experience/training/`、`memory/training/sessions/`）保留作为归档与可追溯来源，本 skill 只汇总可复用知识。

## 维护约定

- 每轮新题：结构化笔记 → 去重/抽象后并入对应 `references/<domain>.md` → 必要时更新本文件的“知识地图/速查” → 给出 changelog 与 diff 摘要，经用户确认后再继续或同步。
- 不写真实秘密、会话 state 的敏感值或未脱敏目标输出；来源网站写在 reference 内，不按网站拆文件。
