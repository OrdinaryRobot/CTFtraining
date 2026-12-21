---
schema_version: 1
technique_id: "misc/lightsocks-http-known-plaintext"
name: "Lightsocks HTTP 已知明文恢复字节替换表"
category: misc
subcategory: "network-forensics/known-plaintext"
status: draft
confidence: medium
prerequisites: ["Lightsocks 的 Cipher 是 256 字节替换表", "能重组 TCP 双向流", "流量中经代理的是已知协议（HTTP）"]
tools: ["python", "scapy", "tshark", "zlib/zipfile", "bkcrack"]
verified_on: "2026-12-17"
last_reviewed: "2026-12-17"
source_sessions: ["20261217-rwctf6-misc-truth-of-plain"]
references: ["https://github.com/leecade/lightsocks (公开源码 fork)", "https://github.com/chaitin/Real-World-CTF-6th-Challenges"]
tags: ["lightsocks", "known-plaintext", "substitution", "zipcrypto"]
---

# 技巧：Lightsocks HTTP 已知明文恢复字节替换表

## 1. 一句话说明

Lightsocks 对每个明文字节做固定 256 字节替换；用 SOCKS5 握手与代理内 HTTP 请求的固定明文恢复 cipher→plain 映射，再用密文的相等模式补全，即可解出 HTTP 响应（本会话据此得到 `key` 文本与 32 位提示）。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | TCP 端口流量随机但带固定握手长度；目标用 Lightsocks 公开算法（`Cipher.encode/decode` 为固定字节替换）；明文协议是 HTTP/SSH 等可预测格式 |
| 前提 | 能正确按 TCP seq 重组并去掉 Padding；知道 SOCKS5 版本/命令字段；明文总符号数不超过可用映射验证手段 |
| 失效/不适用 | 非 Lightsocks/密码表未知且无法预测任何明文；多字节加密或压缩后的明文；自建非常规扩展 |
| 常见误判 | 将 Ethernet Padding 当 payload 造成“重叠”；把大写/小写字符映射混为一个（替换表区分大小写）；把提示密码直接套外层加密 ZIP |

## 3. 侦察与确认

1. `tshark -r packet.pcap -q -z io,phs`；按 TCP 4-tuple 与会话端口定位可疑代理端口（本会话 7009）。
2. 摘出 c2s 前几字节；Lightsocks SOCKS5 请求解码后应见 `05 01 00`（或方法握手）与 `05 01 00 01` CONNECT 头。
3. 读公开源码确认：`Cipher.encode` 用 256 项 `encodePassword[plain]`，`decode` 用逆表；无 IV、无流式 keystream。

## 4. 步骤（最小可复现）

1. 用 scapy 重组双向流：对每段取 `n = ip.len - ip.ihl*4 - tcp.dataofs*4`，只取 `Raw[:n]`，避免 Padding 污染。
2. 用 SOCKS5/HTTP 固定明文做 crib（例如 `GET /`、`HTTP/1.1`、`Host: `、`User-Agent: Wget/1.21.2`、`Connection: Keep-Alive`），得 cipher→plain 初表。
3. 用重复模式补全未知 cipher，检查映射是否一对一；若同一明文对应两个 cipher，说明至少一个 crib 误判，回头修正。
4. 解 `/key` 响应，先与 `Secret.zip` 的 `key` 条目 CRC32（`0x89164568`）核对；重压明文（raw deflate，level 6/9，1032B），再用 bkcrack 已知明文攻击。

```text
# 本会话的端到端复现（需本地 memory/data/raw 官方附件与 tooling/tools/local/bkcrack）
ctf-python memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py
# 核心 bkcrack 步骤
bkcrack -c key_encrypted.bin -p key_deflate_fixed_l6.bin
bkcrack -C Secret.zip -k <X> <Y> <Z> -D Secret_decrypted.zip
```

## 5. 验证方法

- 明文逐字节验证：`zlib.crc32(key_plain) == zipinfo.CRC` 且长度等于 `file_size`；解压内层条目 `zipfile` CRC 通过。
- 失败的典型表现：`Bad password`（外层 ZipCrypto）、压缩长度对不上、bkcrack 找不到 keys。

## 6. 变体与边界

- 变体：HTTP/1.0/1.1 响应头、SOCKS5 CONNECT 的目标 IP/端口可提供更多 crib；两个不同连接共享同一替换表可交叉验证。
- 环境差异：不同 zlib/Info-ZIP 版本 deflate 输出可能差 1 字节；CRC 与长度正确后可用 Info-ZIP 3.0 或 zlib level 6/9 生成候选。
- 不可据此绕过加密强度：本技巧利用的是算法本身（简单替换）与已知明文，不是随机密钥的弱点。

## 7. 证据

- 来源会话：`20261217-rwctf6-misc-truth-of-plain`；脚本 `scripts/solve.py`；`tool-log.jsonl` steps 5–11。
- `verified_on`：2026-12-17；明文 CRC、deflate 长度、bkcrack keys、ZipCrypto 解密均通过。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261217-known-plaintext-crc-gate`
- 相关失败：`FAIL-20261217-unverified-plaintext-mapping`
- 变更：2026-12-17 初稿（lead）；2026-12-20 修正目录迁移后的旧路径（内容未变）
