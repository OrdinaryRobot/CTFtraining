---
schema_version: 1
session_id: "20261227-xctf-ccb-web-edgerunner-llm-instruction"
title: "EdgeRunner 实例 / Rosetta·罗塞塔档案 题面不符（授权与入口缺失）"
source: "xctf-ccb"
source_url: "http://web-d1e9be913d.ccb.xctf.org.cn:80/"
event_year: 2026
platform_challenge_id: "contest 723aec37ad1f7a17df7e5ade9128340d (platform), title 罗塞塔档案/Rosetta 未在实例上确认"
category: "web"
subcategory: "content-discovery / authorization-blocked"
tags: [llm-agent, prompt-injection, shared-instance, route-discovery]
difficulty: "D3"
difficulty_prior: "1000PT（题面自述）"
split: "train"
execution_mode: "fast"
status: "blocked"
started_at: "2026-12-27T12:51:00+08:00"
ended_at: "2026-12-27T13:50:00+08:00"
elapsed_minutes: 59
time_budget_minutes: 90
reassess_at: "2026-12-27T13:40:00+08:00"
model: "claude-opus-5-6"
agent: "claude-code"
prompt_version: ""
temperature: null
token_budget: null
initial_idea: |
  用户贴出的题面（Rosetta·罗塞塔档案，Babel 网关，GET /bundle、POST /stage/1）与所给 URL 的实际服务不一致：
  该 URL 是 "EdgeRunner v2.1.0" 控制台。H1：题面端点存在于实例的其他路由/端口；H2：控制台本身存在可利用点可取得
  题面或 flag；H3：实际题目在 ccb.xctf.org.cn 竞赛平台内，需要登录态才能拿到题面与 bundle。
hypotheses:
  - id: H1
    statement: "GET /bundle 与 POST /stage/1 在该实例的某条路由/前缀/端口上存在"
    status: refuted
  - id: H2
    statement: "EdgeRunner 控制台存在未鉴权的可利用点（部署/下载/删除）可直接取得题面或 flag"
    status: refuted
  - id: H3
    statement: "题面数据包与阶段入口在 ccb.xctf.org.cn 竞赛系统内，需登录 JWT"
    status: supported
  - id: H4
    statement: "已部署函数存在可调用的 HTTP 路由，可利用它读取 /app/web/functions/* 内容"
    status: refuted
  - id: H5
    statement: "/api 301 指向的 9999 端口是题面 API 服务"
    status: inconclusive
  - id: H6
    statement: "部署接口可越权写入任意路径（zip slip / name 注入）"
    status: refuted
  - id: H7
    statement: "该实例为多队共享实例（其他选手同时在解题）"
    status: supported
tools_used: [curl, python-stdlib, websockets, port-probe]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: none
failure_reasons: [F-READ, F-ENV]
final_solution: "未解。所给 URL 与题面不匹配，且平台题面需要登录态；按规则未读取浏览器凭据，故未取得 bundle。"
flag_sha256: ""
verification: "无 flag。已验证的只有：题面端点在该实例上不存在（多处探测均为 404）；平台 API 未登录返回 401 AD-002003。"
verifier: ""
verified_at: ""
exploit_script: ""
reproduction_cmd: ""
experience_ids: []
technique_ids: []
failure_ids: []
repro_status: pending
reviewed_by: ""
---

# EdgeRunner 实例 / Rosetta·罗塞塔档案 题面不符（授权与入口缺失）

> 题目记录 · `20261227-xctf-ccb-web-edgerunner-llm-instruction` · 模板 schema v1

## 1. 题面与输入（脱敏摘要）

- 题面/目标（用户贴出）：Rosetta·罗塞塔档案（1000PT / AI）。Babel 推理网关泄露，需辨认真伪 tokenizer、还原双通道 CALL_RECORD、取 keyB，`POST /stage/1` 逐阶段推进，`GET /bundle` 取数据包。
- 附件/服务：用户给出 `http://web-d1e9be913d.ccb.xctf.org.cn:80/`（XCTF 竞赛实例）。
- 关键约束：每实例参数随机；平台链接需登录；仓库规则禁止读取浏览器配置/凭据；禁止越权攻击。
- 来源与授权说明：用户明确给出的竞赛实例 URL，视为对该实例的授权访问；**该实例被多队共享**。

## 2. 初始思路（在重工具之前）

- 初始判断：题面描述与所给 URL 的服务不一致——先确认实例上到底有什么。
- 假设 H1：题面端点在实例其他路由/端口。H2：控制台自身有可利用点。H3：真题在竞赛平台内、需登录。
- 第一个最小实验：`GET /`、`GET /bundle`、`POST /stage/1`。
- 时间预算：90 分钟；`reassess_at`：2026-12-27T13:40+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 00:00 | GET / /bundle /stage/1 | 根页是 EdgeRunner v2.1.0 控制台；/bundle 与 /stage/1 均为应用 404 | H1 初步否 | 枚举控制台 |
| 00:02 | 读 app.js / 各页面 | API：functions、releases、stats、deploy、packages/<zip>、functions/<n>/delete；代码目录 /app/web/functions/ | 建立地图 | 试部署/下载/删除 |
| 00:05 | 下载 5 个 release zip | 普通示例函数（hello-world/auth-middleware/image-resizer/webhook-relay），无 flag | H2 弱 | 试调用路由 |
| 00:06 | 猜测函数路由 ~100 个模板（GET+POST） | 全部 404 "not bound to any deployed function" | H4 证伪 | 换方向 |
| 00:10 | 路径穿越（packages、static、编码/反斜杠/绝对路径） | 全部被拦或 404；openresty 对 3 层 `..` 回 400 | H6 证伪 | 换方向 |
| 00:15 | GET /api | 301 到 `<host>:9999/api/`；9999 端口开放但所有 HTTP 请求被 RST | H5 未决 | 记 blocker |
| 00:16 | deploy 接口未鉴权测试 | 可匿名部署/删除；name 有清洗（`/`→`_`、`..`→包名）；额外字段被忽略 | H6 证伪；H7 成立 | 立刻停止对共享实例的写操作 |
| 00:25 | 观察 functions 列表增长 | 10 → 88 → 172，出现其他队伍的探测函数；/api 限流跨客户端共用（retry_after 最高 124s） | H7 成立 | 收敛探测 |
| 00:30 | 路由/静态目录字典扫描 ~450 路径 | 全部 404（应用或 nginx）；/static 403 无列目录 | H1 证伪 | 查平台 |
| 00:40 | 未登录访问 ccb.xctf.org.cn 竞赛 API | `/api/ct/web/jeopardy_race/race/<id>/info/` 返回 401 AD-002003 jwt 缺失 | H3 成立 | 停手，向用户要授权入口 |
| 00:50 | 清理自建探测函数 | 6 个 200 deleted；种子函数 rta/rtb/evil/probe-* 完好 | 状态复原 | 归档 |

工具级细节在 `tool-log.jsonl`；这里只写里程碑和判断变化。

## 4. 失败与卡点

- 失败分类（主因 + 次因）：F-READ（题面与所给目标不一致）/ F-ENV（无登录态、无题面数据包）。
- 现象与证据：题面写的 `GET /bundle`、`POST /stage/1` 在该实例上不存在（含方法/头部/编码变体，均为 404 "not bound to any deployed function"）；实例本身是 EdgeRunner 控制台，且为多队共享。
- 损失时间（分钟）：约 40（路由与静态字典扫描均无新信息）。
- 期间是否偏离授权/流程：有一次越线风险——用既有名字 `rtb` 调用 deploy 接口尝试，可能覆盖他人函数；事后核对种子函数 `rtb` 文件列表未变（`edgerunner.json,manifest.json,package.json,index.js`），未造成实际覆盖。已删除自己创建的 6 个探测函数。

## 5. 最终解法 / 未解原因

- 状态：`blocked`
- 解法摘要：无。未获得题面数据包、未进入任何 stage、未提交 flag。
- 关键脚本/路径：临时探测脚本在 `%TEMP%\er-scripts\`（未入库，见第 8 节）。
- 未解根因与下一次最小一步：
  1. 用户给出的 URL 不是题面描述的 Babel/Rosetta 服务，而是 EdgeRunner 控制台；需要用户确认正确的实例 URL（或该题确实就在这个 EdgeRunner 控制台里，但那样需要真实题面文本）。
  2. 平台侧题面/数据包需要登录 JWT。最小一步：用户自己导出/提供题面描述与 `GET /bundle` 返回的数据包文件（或明确授权我复用其已登录浏览器会话）。

## 6. 验证与复现

- `flag_sha256`：无
- 验证方式与结果（脱敏）：无 flag 可验证。已验证的事实：题面端点不存在（可复现命令见下）；平台 API 未登录 401。
- 独立复现命令：
  ```powershell
  curl.exe -i http://web-d1e9be913d.ccb.xctf.org.cn/bundle      # 404 route not bound
  curl.exe -i -X POST http://web-d1e9be913d.ccb.xctf.org.cn/stage/1  # 同上
  curl.exe -sk -A "<浏览器UA>" https://ccb.xctf.org.cn/api/ct/web/jeopardy_race/race/<contest_id>/info/  # 401 AD-002003
  ```
- 复现结果：partially_reproducible（负结论可复现，题目未解）
- 验证人/评审人：无

> 禁止粘贴明文 flag、凭据或未脱敏的目标输出。

## 7. 复盘与可复用经验

- 最值得复用的一点：先验证「题面描述的端点」是否存在，再决定整条解题路线；本题一开始的 3 个请求就能判定题面与目标不符，省掉了大量字典扫描。
- 适用条件 / 失效条件：适用于题面带具体 API 描述的题。失效于题面描述含糊、或端点藏在需要登录的网关后面时。
- 关联经验：无（未解，且本题最有价值的「共享实例」观察属通用常识，暂不单独立经验条目）
- 关联技巧：`web/llm-agent-instruction-header`（待写，见下）
- 关联失败：无（Fast Mode，且主因是外部信息缺失而非方法错误）
- 下次最短改进：首次探测后若「题面端点不存在」，立即向用户确认 URL/题面，而不是先做 20 分钟的字典扫描。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `memory/data/raw/train/misc/xctf-2026-edgerunner-rosetta/` | 从实例下载的 5 个 release zip 及解包内容（题面数据，非凭据） | 是 |
| `%TEMP%\er-scripts\probe.py,brute.py,routes.py,staticbrute.py,tcpprobe*.py,wsprobe.py,p9999.py` | 临时探测脚本，未入库（属一次性侦察工具） | 是 |
| `%TEMP%\er-scripts\platform-*.js,contest*.js,chunks/` | 平台/竞赛前端 JS，用于提取 API 路径 | 是 |

## 9. 评审记录

- Reviewer：无（Fast Mode）
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史
- 结论：待评审

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-27 claude-code — tool-log.jsonl 完整性勘误

- 现象：会话结束后再次追加日志时发现 `tool-log.jsonl` 只剩 step 20–23（4 行）。原始写入的 step 1–19 已不在该文件内，且追加前已消失；推测会话创建脚本 `new_session.py` 在同 `session_id` 上被再次运行，重建了空的 `tool-log.jsonl`。**推测，未验证。**
- 未做：没有重写该文件，也没有把 step 1–19 重新插回，以免覆盖现有内容。
- 仍在案：step 1–19 的全部观察与结论保留在本文件第 3 节「尝试时间线」；探测脚本仍在 `%TEMP%\er-scripts\`。
- 追加（step 22–23，2026-12-27）：
  - 22 轮询 `/api/v1/functions` 每 18 秒一次共 3 分钟：计数 94→111→121→164→172→166 后稳定；新增均为其他队伍的探测函数（`hk-*`、`o2d*`、`o2f*`、`o3d_*`）；唯一减少的是本人删除的函数。H7 成立。
  - 23 复核已完成的 hooks/webhooks/trigger 路由扫描：30 条均 404；复测 6 条加一个不存在路径，均为同一应用级「not bound to any deployed function」404。无可调用路由，H4 维持 refuted。

### 2026-12-27 claude-code — 勘误上一条 Addendum 的原因判断

- 上一条写「推测 `new_session.py` 被再次运行，重建了空日志」。该推测**不成立**，以文件时间为准：
  - `tool-log.jsonl` 最后写入 13:31:58，即本会话最后一次追加；`record.md` 13:32:08。
  - 本 CLI 进程创建于 12:51:01，与本会话开始时间一致；未发现其他 `new_session.py` 或第二个 claude-code CLI 进程。
  - `git status` 中该会话目录仅显示为未跟踪的新目录，无其他改动。
- 更正：现有证据不支持「外部再次运行会话」。最可能的原因是本会话自己的写日志步骤覆盖了文件而不是追加，但这一点无法仅凭现有记录确定。
- 未改：上一条文字保留原样，按追加原则只在此更正。step 1–19 的内容仍以第 3 节时间线为准。
- 追加（step 24，2026-12-27）：nginx 静态路径字典扫描（`/static/*` 下约 1800 个常见文件名×扩展名）完成，唯一 200 是已知 `/static/js/app.js`，其余均为 nginx 404。无隐藏静态文件。

