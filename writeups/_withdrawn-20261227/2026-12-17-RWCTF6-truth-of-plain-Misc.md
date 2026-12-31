# RWCTF6 · The truth of Plain（Misc）题解

- **题目**：The truth of Plain（Real World CTF 6th 资格赛）
- **类型**：Misc / 密码学 / 压缩包 / 流量
- **难度**：D2
- **结果**：打通；flag 格式 `rwctf{64hex}`，SHA-256 `6e2d3649…`（原平台已归档，本地复现）
- **题型特征**：多层编码套娃——流量 → 替换表 → 提示密码 → CRC 已知明文 → ZipCrypto 爆破

---

## 1. 题面资产

一段 TCP 流量（LIGHTSOCKS 协议）+ 一个 `Secret.zip`。要拿到 zip 里的 `Document/flag`。

---

## 2. 解题流水线（六步）

```
TCP 流重组 → 解 LIGHTSOCKS → HTTP 固定明文恢复替换表
   → 解码 /key 得 32 位提示 → CRC32 验证已知明文
   → 生成 raw deflate 明文 → bkcrack 恢复 ZipCrypto 密钥
   → 解密 Secret.zip → 用提示密码开 Document.zip → flag
```

### 2.1 流量重组 + 替换表恢复

LIGHTSOCKS 是自定义的“类 SOCKS”协议，载荷做了**字节替换**。HTTP 报文有大量固定明文（`GET / HTTP/1.1`、`Host:` 等）——把密文和已知明文对齐，即可反推整张 256 字节替换表，还原全部流量。

### 2.2 `/key` 暗示

还原后的 HTTP 里有 `/key` 请求，响应是一段编码串；按替换表解码得到 **32 位提示密码**（后面开 Document.zip 用）。

### 2.3 CRC32 已知明文

`Secret.zip` 里的 `key` 条目，其 **CRC32 = `0x89164568`**。已知明文攻击（plaintext attack）需要“明文的开头若干字节”——

1. 用提示密码的编码变体 + CRC32 约束，验证/构造出 `key` 条目的真实明文；
2. 再把该明文按 raw deflate（zip 的压缩方式）生成对应密文段，喂给 **bkcrack**。

### 2.4 bkcrack 爆 ZipCrypto

`bkcrack` 是 ZipCrypto（传统 zip 加密，非 AES）的已知明文攻击工具：

```bash
bkcrack -C Secret.zip -c key -p key_plain.bin
```

恢复出 12 字节内部密钥后，可解密整个 `Secret.zip` → 得到 `Document.zip` + `key`。

### 2.5 开最后一层

`Document.zip` 用前面拿到的**提示密码**解开，`Document/flag` 即 flag。zipfile 的 CRC 校验通过。

---

## 3. 核心脚本

端到端脚本：`memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`

---

## 4. 生僻词/缩写

| 生僻词 | 含义 |
|---|---|
| LIGHTSOCKS | 本题自定义的类 SOCKS 流量协议名 |
| 字节替换表 | 每个字节被映射成另一个字节的密码表 |
| CRC32 | 循环冗余校验，zip 用它校验条目完整性 |
| raw deflate | zip 内部不带 zlib 头的 DEFLATE 压缩流 |
| bkcrack | ZipCrypto 已知明文攻击工具（Biham-Kocher 改进版） |
| ZipCrypto | 传统 zip 加密算法，已被证明弱于 AES |
| 已知明文攻击 | 攻击者知道部分明文时恢复密钥的攻击方式 |

---

## 5. 举一反三

1. **协议自带明文是密码学题的礼物**：HTTP 头、协议魔数、固定 padding，都是恢复替换表/流密码的支点。
2. **压缩包密码分两层**：外层 `Secret.zip` 是“加密 zip”（要 bkcrack），内层 `Document.zip` 是“普通密码”（提示密码直接开）——别混着打。
3. **CRC 是校验不是加密**：但可以当约束条件参与明文构造，misc 题里高频。
