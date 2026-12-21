# Crypto（密码学）

> 来源网站/赛题：Real World CTF 6th 官方公开归档 "The truth of Plain"（`https://github.com/chaitin/Real-World-CTF-6th-Challenges`，仓库分类为 misc，其密码学部分沉淀在本文件）；bkcrack 工具（`https://github.com/kimci86/bkcrack`，见 `experience/docs/TOOLS.md`）。
> 状态：仅 ZipCrypto 已知明文攻击有实测；其余子方向（RSA/ECC/古典/哈希长度扩展/PRNG 等）标记 **TODO，不编造**。

## 1. ZipCrypto 已知明文攻击 + CRC 门禁（已实测）

### 触发信号
- 有加密 ZIP（ZipCrypto），并拥有/可恢复一段对应的候选明文（例如来自流量还原、提示或同源文件）。
- 候选明文能被目标条目的 CRC32 / 大小 / 压缩算法验证。

### 最小步骤（可复现）
1. **读目标元数据**：用 `zipfile`/`zipinfo` 查看条目名、`ZipInfo.CRC`、`file_size`、压缩方式（compress_type）。本会话条目 `key`：CRC `0x89164568`、2008 字节。
2. **先过 CRC/长度门禁（硬检查，不能跳）**：
   - `zlib.crc32(candidate) == info.CRC` 且 `len(candidate) == info.file_size`；
   - 若候选明文来自人工恢复的替换表，先检查映射一对一：`len(set(M.values())) == len(M)`；冲突（如本会话 `0x2d` 与 `0x45` 都被猜成 `s`）说明至少一个 crib 错了，修正后再算 CRC。
3. **重压匹配**：ZipCrypto 的已知明文须是**压缩后的字节流**。用与目标相同的算法/参数重压候选明文（本会话 raw deflate，level 6/9，得到 1032 字节），长度/CRC 与目标条目对得上才提交给 bkcrack。
4. **bkcrack 两步**：
   ```text
   bkcrack -c key_encrypted.bin -p key_deflate_fixed_l6.bin
   bkcrack -C Secret.zip -k <X> <Y> <Z> -D Secret_decrypted.zip
   ```
   （`key_encrypted.bin` 为从 ZIP 中取出的对应条目密文；`<X> <Y> <Z>` 为第一步恢复的 keys。）
5. **解密后验证**：解压/解码内层条目并通过 `zipfile` CRC；多层题继续用提示/内层密码解下一层（本会话外层解密后得到 Document.zip 与 key，再用提示密码解内层取 flag；明文 flag 不入库，只留 `flag_sha256`）。

### 失败信号与反例
- `Bad password for file` 且候选明文 CRC 不匹配时：**先怀疑映射/ crib/明文恢复错误，再考虑密码或算法问题**。
- CRC 匹配是必要非充分条件；可能碰撞或被篡改，仍需解压 CRC、格式检查或独立复现。
- 不同 zlib/Info-ZIP 版本压缩流可能差 1 字节；以长度、CRC 与 bkcrack 实际成功为准。
- 映射表区分大小写：不要把大写/小写字符映射混为一个；替换表必须等价为一对一映射。

### 证据
- 会话：`20261217-rwctf6-misc-truth-of-plain`（solved，`repro_status: reproduced`）。
- 脚本：`memory/training/sessions/2026/12/20261217-rwctf6-misc-truth-of-plain/scripts/solve.py`（端到端重跑成功）。
- 关键数字：修复 `0x2d -> 'S'` 后 `len(body)=2008`、`crc32(body)=0x89164568` 与 ZIP 条目一致；raw deflate 长度 1032B；bkcrack 恢复 keys 并成功解密；最终 flag 格式与 `flag_sha256` 见该 session `record.md`。
- 关联：`experience/training/techniques/misc/lightsocks-http-known-plaintext.md`、`experiences/misc/EXP-20261217-known-plaintext-crc-gate.md`、`failures/misc/FAIL-20261217-unverified-plaintext-mapping.md`。

## 2. 通用工作法（从上述实测抽象）

- 先读容器/题目元数据里的完整性字段（CRC、大小、哈希、压缩方式），把候选明文先验证再攻击。
- 对替换/映射类恢复，先保证映射无冲突，再做高阶攻击；冲突就是逐字节错误信号。
- 任何“密码错误”先怀疑自己的明文/映射/编码，而不是换工具。

## 3. TODO（尚无实测沉淀）

- [ ] RSA / 小指数 / 共模 / 广播
- [ ] ECC / 离散对数
- [ ] 古典密码与编码辨析
- [ ] 哈希长度扩展 / 签名
- [ ] PRNG / 流密码与分组模式
- [ ] 格密码 / LLL 等进阶题

> 以上未在本地刷过或未总结，保持 TODO；做题后按证据补全。
