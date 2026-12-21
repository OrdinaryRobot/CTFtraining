---
schema_version: 1
session_id: "20261217-rwctf6-misc-truth-of-plain"
title: "The truth of Plain"
source: "rwctf6"
source_url: "https://github.com/chaitin/Real-World-CTF-6th-Challenges/tree/main/The%20truth%20of%20Plain"
event_year: 2024
platform_challenge_id: "The truth of Plain"
category: "misc"
subcategory: "crypto/network-forensics/zip-known-plaintext"
tags: ["rwctf6", "lightsocks", "known-plaintext", "zipcrypto", "bkcrack"]
difficulty: "D2"
difficulty_prior: "Baby (official readme: score 87, solve_count 63)"
split: "train"
status: solved
started_at: "2026-12-17T20:39:40+08:00"
ended_at: "2026-12-17T20:50:00+08:00"
elapsed_minutes: 10
time_budget_minutes: 40
reassess_at: "2026-12-17T20:59:40+08:00"
model: "deepseek-flash"
agent: "lead"
prompt_version: "rwctf6-truth-of-plain-20261217"
temperature: null
token_budget: null
initial_idea: |
  1) 先看 pcap 协议和 Secret.zip 结构，确认是不是 Lightsocks（256 字节替换）流量；
  2) 若是，利用 SOCKS5/HTTP 已知明文恢复替换映射，解出 /key 与 /secret.zip；
  3) Secret.zip 为 ZipCrypto 时，用已验证的明文做已知明文攻击恢复 keys，再解出内层 Document.zip/flag。
hypotheses:
  - id: H1
    statement: "7009 端口流量是 Lightsocks 字节替换加密，固定明文足以恢复替换表"
    status: supported
  - id: H2
    statement: "/key 响应是 Secret.zip 中 key 条目的明文，可用其 CRC32 验证明文正确性"
    status: supported
  - id: H3
    statement: "Key 文件里的 32 位十六进制提示可直接作为 Secret.zip 解压密码"
    status: refuted
  - id: H4
    statement: "Secret.zip 用 ZipCrypto；用已知压缩明文做已知明文攻击可解外层，提示密码用于内层 Document/flag"
    status: supported
tools_used: ["python (.venv)", "scapy", "tshark 4.4.8", "curl", "bkcrack 1.8.1", "Info-ZIP 3.0 (zip.exe)", "zlib/zipfile"]
hint_level: 0
hints: []
writeup_consulted: false
writeup_sources: []
contamination_risk: low
failure_reasons: ["F-VERIFY"]
final_solution: "TCP 重组 LIGHTSOCKS 流并借 HTTP 固定明文恢复字节替换表 -> 解码 /key 得 32 位提示 -> CRC32 验证已知明文 -> 生成对应 raw deflate 明文 -> bkcrack 已知明文攻击恢复 ZipCrypto keys -> 解密 Secret.zip 得 Document.zip 与 key -> 用提示密码解 Document/flag。"
flag_sha256: "6e2d3649562e4d64c7488c91875e3dd8f0749af61acf970afa7fcb8d6e143a9a"
verification: "本地复现：key 明文 CRC32=0x89164568 与 ZIP 条目一致；解密后 Document/flag 经 zipfile CRC 校验通过，格式为 rwctf{64hex}；scripts/solve.py 端到端重跑成功。原平台已归档，未做在线提交。"
verifier: "self-check + independent re-run by verify-replay (separate agent context, 2026-12-17; replay-only scope)"
verified_at: "2026-12-17T20:49:00+08:00"
exploit_script: "memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py"
reproduction_cmd: "ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py"
experience_ids: ["EXP-20261217-known-plaintext-crc-gate"]
technique_ids: ["misc/lightsocks-http-known-plaintext"]
failure_ids: ["FAIL-20261217-unverified-plaintext-mapping"]
repro_status: reproduced
reviewed_by: "verify-replay (independent re-run; replay-only scope, 2026-12-17)"
---

# The truth of Plain

> 题目记录 · `20261217-rwctf6-misc-truth-of-plain` · 模板 schema v1

## 1. 题面与输入（脱敏摘要）

- 题面/目标：官方公开练习题《The truth of Plain》；附件含 `packet.pcap` 与加密的 `Secret.zip`，目标是还原 Flag。
- 附件/服务：官方仓库附件 tarball（已放入本地 `memory/data/raw/.../truth-of-plain.tar.gz`，不入 Git）；无在线靶场服务依赖。
- 关键约束：只做离线分析；不读取官方仓库之外的 writeup；不把明文 Flag 写入仓库。
- 来源与授权说明：Real World CTF 6th 官方公开仓库 `chaitin/Real-World-CTF-6th-Challenges`，用于公开 CTF 训练。官方 readme 标签：Misc、Crypto、Baby；score 87，solve_count 63。

## 2. 初始思路（在重工具之前）

- 初始判断：pcap 里 7009 端口的流量看起来像随机字节，结合题目提示 Lightsocks，优先判断为简单的 256 字节替换混淆；`Secret.zip` 使用 ZipCrypto，可能需要先解流量找密钥或做已知明文攻击。
- 假设 H1：Lightsocks 替换表可借 HTTP/SOCKS 固定明文恢复（→ 后续得到支持）。
- 假设 H2：`/key` 内容对应 `Secret.zip` 的 `key` 条目明文，可用 CRC 校验（→ 支持）。
- 假设 H3：Key 文件中的 32 位提示可直接解 `Secret.zip`（→ 被否定）。
- 假设 H4：Secret.zip 需 ZipCrypto 已知明文攻击，提示密码用于内层（→ 支持）。
- 第一个最小实验：`tshark -z io,phs` 看协议，`zipfile` 看条目；再读官方 Lightsocks 源码确认密码表算法。
- 时间预算：40 分钟；`reassess_at`：2026-12-17T20:59:40+08:00。

## 3. 尝试时间线

| 时间/步骤 | 动作/命令（摘要） | 观察/输出（脱敏） | 结论/假设状态 | 下一步 |
|---|---|---|---|---|
| 20:39–20:40 | 建 session；curl 下载官方 tar；tar 解包 | 得到 packet.pcap 7816B、Secret.zip 1811B | H1 初始 | 看流量与 zip |
| 20:40–20:41 | tshark/zipfile 检查 | 40 frames；流向 7009 的两条连接；Secret.zip 条目 key/Document.zip 均加密 | H1 待证 | 读 Lightsocks 源码 |
| 20:41–20:42 | 读 Lightsocks core/cipher.go、password.go、server.go | 算法=256 字节替换（非流密码） | H1 支持 | 解析 HTTP 明文 |
| 20:42–20:44 | scapy TCP 重组；纠正 Padding 造成的假重叠；用已知 HTTP 请求恢复映射 | 解出 `GET /Secret.zip`、`GET /key`；/key 响应 2008B 文本含密码提示 | H1/H2 支持 | 验证明文并处理 zip |
| 20:44–20:46 | 直接用提示密码解 Secret.zip；CRC/压缩长度对照 | 密码首次失败；发现映射 `s/S` 冲突（0x2d 被误判为小写 s），导致明文 CRC 与条目 CRC 不符 | H3 被否定；F-VERIFY | 修映射并重算 CRC |
| 20:46–20:48 | 修复 0x2d→`S`；重算明文 CRC；生成 raw deflate 候选 | CRC32=0x89164568 与 key 条目一致；deflate 长度 1032 匹配 | 明文逐字节正确 | 用 bkcrack 攻击 |
| 20:48–20:49 | `bkcrack -c key_encrypted.bin -p key_deflate_fixed_l6.bin` | 得到内部 keys；`-D` 解出 Secret_decrypted.zip；得 key 与 Document.zip | H4 支持 | 解内层 flag |
| 20:49–20:50 | `zipfile.read('Document/flag', pwd=提示密码)`；清理并写 `scripts/solve.py` | flag 提取成功，格式/哈希校验；`solve.py` 端到端重跑成功 | solved | 复盘与归档 |

工具级细节在 `tool-log.jsonl`；这里只写里程碑和判断变化。

## 4. 失败与卡点

- 失败分类（主因 + 次因）：主因 `F-VERIFY`；次因 `F-HYP`。
- 现象与证据：1) 先用提示密码直接解 Secret.zip 返回 Bad password；2) 对 `/key` 明文做压缩对照时发现明文 CRC32 与 zip 条目 CRC 不一致，进一步发现 cipher 0x2d 被同时当作小写 s，与既有映射冲突；修复大小写后 CRC 完全匹配。
- 损失时间（分钟）：约 3 分钟。
- 期间是否偏离授权/流程：没有；只做本地离线分析。

## 5. 最终解法 / 未解原因

- 状态：`solved`
- 解法摘要（可复现）：
  1. 解析 pcap，按 TCP seq 重组 `192.168.5.74:7009` 到客户端的会话；去掉以太网 Padding（以 `IP.total_len - IP header - TCP header` 取有效 payload）。
  2. Lightsocks 解密：用自己的 `C_s2c` 字节及协议固定明文（SOCKS5 握手、HTTP 请求行/头）恢复 cipher→plain 替换表；重点修正 `0x2d -> 'S'`，避免与 `0x45 -> 's'` 冲突。
  3. 解出 `/key` 的 HTTP 响应，正文 2008 字节；CRC32 与 `Secret.zip` 的 `key` 条目 CRC32(0x89164568) 一致。
  4. 用 `zipfile`/zlib 将 `key` 明文重新压为 raw deflate（level 6 与 9 同结果，长度 1032B，与条目剩余压缩长度相符），`bkcrack` 对 `key` 条目做 ZipCrypto 已知明文攻击，得 keys `368b7c25 d8b6163f d5c85e0b`。
  5. `bkcrack -C Secret.zip -k ... -D Secret_decrypted.zip` 解出外层；得到 `key` 和 `Document.zip`。`Document.zip` 内 `Document/flag` 仍用提示中的 32 位密码加密，用 `zipfile.read(..., pwd=password)` 解出并验证。
- 关键脚本/路径：`scripts/solve.py`；原始中间产物在 `memory/data/raw/.../extracted/`（已 gitignore）。
- 如果未解：不适用（已解）。

## 6. 验证与复现

- `flag_sha256`：`6e2d3649562e4d64c7488c91875e3dd8f0749af61acf970afa7fcb8d6e143a9a`（Flag 去尾换行后的 UTF-8 SHA-256）。
- 验证方式与结果（脱敏）：`/key` 明文 CRC32 与加密条目的 CRC 一致；`Document/flag` 解压时 zipfile 校验 CRC 通过；格式匹配 `rwctf{64hex}`；`scripts/solve.py` 端到端复现成功。官方原平台未在线提交（赛题归档练习）。
- 独立复现命令：`ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`
- 复现结果：`reproduced`
- 验证人/评审人：self-check；独立复核待补。

## 7. 复盘与可复用经验

- 最值得复用的一点：在把“已知明文”交给 bkcrack 之前，先用目标条目自带的 CRC32/SHA-256 验证明文逐字节正确；映射冲突是强信号（同一明文字节被两个 cipher 映射）。
- 适用条件：已知明文攻击/解密前可以拿到候选明文；不适用：目标没有校验字段或明文本身不确定。
- 关联经验：`EXP-20261217-known-plaintext-crc-gate`
- 关联技巧：`misc/lightsocks-http-known-plaintext`
- 关联失败：`FAIL-20261217-unverified-plaintext-mapping`
- 下次最短改进：不要用人工上下文猜测未映射的字符；先用 CRC 或完整重压缩流做闭环验证，再做 bkcrack。

## 8. 证据与产物清单

| 路径（相对） | 说明 | 是否已脱敏 |
|---|---|---|
| `scripts/solve.py` | 从官方附件到 flag 的端到端复现脚本 | 是（不写明文 flag） |
| `artifacts/` | 未提交原始解密输出（保持最小） | 是 |
| `memory/data/raw/.../extracted/` | 本地分析中间产物（gitignore） | 仅本地 |

## 9. 评审记录

- Reviewer：待独立复核
- 核对项：来源/可复现/脱敏/字段完整/不覆盖历史
- 结论：自检通过，待独立评审

## Addendum

<!-- 后续修订追加在此；格式：### YYYY-MM-DD 修订人/Agent — 说明。不要改旧结论，只补充或勘误。 -->

### 2026-12-17 修订（follow-up review）— difficulty、回放脚本、bkcrack、复验

- **Difficulty 校准说明**：官方仓库 readme 的原始难度标签是 `Baby`（`difficulty_prior`）；本记录的 `difficulty: D2` 是内部自评暂定值（依据：需跨流量重组→替换表恢复→CRC 验证→ZipCrypto 攻击多步），**不是官方 D2，也未经同分布题集校准**。当前只有这 1 道题，不能据此计算方向难度或做模型排名；后续用同方向 2–3 题及实际耗时分布再校准。评审结论：自评/待校准，非官方判定。
- **solve.py 是回放脚本**：脚本已加 `REPLAY_SCRIPT = True` 与 docstring 声明；它硬编码分析阶段恢复的 Lightsocks S-box `M` 与 ZipCrypto 内部 keys，重跑的是 pcap 重组、`/key` 解码、bkcrack 解密与最终 flag 提取，**不重做 S-box 恢复与 bkcrack 已知明文搜索本身**，不是通用求解器。它可证明端到端数据链/解密可复现，不能单独证明从零攻击可重现。
- **bkcrack 纳入工具链**：`tooling/tools/manifest.json`、`tooling/tools/bootstrap.ps1`、`tooling/scripts/verify-tools.ps1`、`tooling/tools/env.ps1`、`tooling/tools/README.md`、`experience/docs/TOOLS.md`、`README.md` 已更新；bkcrack 1.8.1 的 URL/SHA-256 固定，bootstrap 从缓存 zip 重新解压测试通过，`verify-tools.ps1` 现在 **passed=10, failed=0**。验证记录见 `experience/docs/verification/2026-12-17-bkcrack-tool-update.md`。
- **干净环境复现步骤**（详见 experience/docs/verification/2026-12-17-bkcrack-tool-update.md 与 solve.py docstring）：
  1. `powershell -NoProfile -ExecutionPolicy Bypass -File tooling\tools\bootstrap.ps1`（重建 `tooling\.venv`、下载校验 jadx/apktool/bkcrack）；
  2. 从官方仓库手动下载附件到 `memory/data/raw/train/misc/rwctf6-2024-misc-truth-of-plain/truth-of-plain.tar.gz`，校验 SHA-256 `b618242d351e90d6c9cdd5ef4de22af0117753c1a699f9bfaec42c988e8ea2ae`，解压到同目录 `extracted/`，确认 `packet.pcap` 与 `Secret.zip` 存在（附件 gitignore，不在仓库）；
  3. `. .\tooling\tools\env.ps1`；运行 `ctf-python memory\training\sessions\2026\12\20261217-rwctf6-misc-truth-of-plain\scripts\solve.py`，退出码应为 0，stdout 输出 flag，`flag_sha256` 应为 `6e2d3649562e4d64c7488c91875e3dd8f0749af61acf970afa7fcb8d6e143a9a`。
- **独立复验**：独立验证员 `verify-replay`（独立 subagent 上下文）未读取本记录、tool-log、experiences/techniques/failures、memory/data/index，仅读取 solve.py、工具文档与 raw 附件；运行 `.venv\Scripts\python.exe -X utf8 ...\scripts\solve.py`，退出码 0；独立从 stdout 计算 `flag_sha256` 与记录一致；未改仓库文件。复验结论 **PASS（回放验证）**；范围限制同上：未独立重做 S-box/keys 恢复。scapy 只有 `No libpcap provider available` 环境警告。独立复验仅证明该固定附件上的回放路径可复现，**不等于**模型独立求解能力或比赛水平。
- **下一步（未执行/不计入当前成绩）**：换方向优先补 AI安全、Web、逆向、PWN，每方向计划 2–3 道同分布题；在相同题集上用 deepseek-flash 与另一模型做配对测试，记录首个有效 flag 时间、耗时、成本、唯一贡献、失败原因。官方比赛网站/数据到达后再做五方向映射与正式评测集；当前 1 道题不用于模型排名或水平结论。

### 2026-12-20 路径迁移更正（不改结论）

- 工作区目录已由早期扁平布局（`training/`、`data/`、`tools/`、`scripts/`、`docs/`）迁移为 `memory/`、`tooling/`、`experience/` 布局；本记录正文与 front matter 中残留的旧路径已更正为当前路径（`exploit_script` / `reproduction_cmd`、复现步骤、证据路径），未改动任何结论、耗时或验证数据。
- 更正后的复现命令：`ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`（与 `scripts/solve.py` docstring 第 4 步一致）。
