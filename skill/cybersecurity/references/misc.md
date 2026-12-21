# Misc / 流量与压缩包取证

> 来源网站/赛题：Real World CTF 6th 官方公开归档 "The truth of Plain"（`https://github.com/chaitin/Real-World-CTF-6th-Challenges`）；Lightsocks 公开源码 fork（`https://github.com/leecade/lightsocks`）；工具：tshark/scapy/python/bkcrack。
> 状态：已有网络流量重组 + 替换表恢复 + 压缩包取证实测；其它 misc 子方向（隐写、内存取证、移动/文档取证等）标记 **TODO，不编造**。

## 1. 流量取证：从 pcap 到可读明文

### 侦察
1. `tshark -r packet.pcap -q -z io,phs` 看协议分层/端口；按 TCP 4-tuple 与会话端口定位可疑代理端口（本会话 7009）。
2. 摘出 client→server 前几字节：Lightsocks/SOCKS5 应见 `05 01 00`（方法握手）与 `05 01 00 01`（CONNECT 头）。
3. 核对协议公开源码/格式，再决定如何重组（本会话确认为 Lightsocks 256 字节固定替换表）。

### TCP 重组要点（scapy）
- 计算真实 payload 长度：`n = ip.len - ip.ihl*4 - tcp.dataofs*4`，只取 `Raw[:n]`，**不要**把 Ethernet padding 当 payload（否则重叠/乱码）。
- 按 seq/方向重组双向流；两边共享同一替换表时可交叉验证。

## 2. Lightsocks 已知明文替换表恢复（已实测）

### 原理
- Lightsocks `Cipher` 是固定 256 字节替换表：`encode` 用 `encodePassword[plain]`，`decode` 用逆表；无 IV、无流式 keystream。同一明文字节永远对应同一密文字节。

### 步骤
1. 用可预测的明文协议做 crib：SOCKS5 握手、HTTP 请求/响应固定串（`GET /`、`HTTP/1.1`、`Host: `、`User-Agent: Wget/1.21.2`、`Connection: Keep-Alive` 等），建立 cipher→plain 初表。
2. 利用密文的相等模式补全未知字节；检查映射是否一对一；出现冲突立刻回头修正 crib（注意区分大小写）。
3. 解码目标响应（本会话 `/key` HTTP 响应）；先用 ZIP 条目 CRC32/大小验证候选明文（见 `references/crypto.md` §1），再进入 ZipCrypto/bkcrack 步骤。
4. 端到端顺序：TCP 重组 → 恢复替换表 → 解 `/key` 得 32 位提示 → CRC 校验 → 重压 deflate → bkcrack 恢复 keys → 解密 Secret.zip → 内层 Document.zip 用提示密码解 → 取 flag（只存 `flag_sha256`）。

### 证据
- 会话：`20261217-rwctf6-misc-truth-of-plain`（solved，10 分钟，`repro_status: reproduced`）。
- 脚本与日志：`memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`、`tool-log.jsonl` steps 5–11。
- 技巧原文：`experience/training/techniques/misc/lightsocks-http-known-plaintext.md`；经验：`EXP-20261217-known-plaintext-crc-gate.md`；失败：`FAIL-20261217-unverified-plaintext-mapping.md`。

## 3. 通用避坑

- 重组前先确认包头字段与 padding 边界；否则任何后续还原都不可信。
- 替换表恢复后先验一对一映射与目标 CRC；不要直接拿提示密码反复试解外层 ZIP。
- 明文/秘密值不入库；只在本地 gitignored state/raw 里保留，记录中只留方法、reward/校验结果与 `flag_sha256`。

## 4. TODO（尚无实测沉淀）

- [ ] 隐写（图片/音频/文档）
- [ ] 内存取证 / 磁盘取证
- [ ] 日志分析 / 编码与文件识别
- [ ] 移动端 / 游戏 / 杂项编码

> 做题后按实测证据补全，不预先编造。
