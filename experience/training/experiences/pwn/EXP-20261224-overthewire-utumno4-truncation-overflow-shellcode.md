---
schema_version: 1
experience_id: "EXP-20261224-overthewire-utumno4-truncation-overflow-shellcode"
title: "OverTheWire Utumno4：16 位长度截断 + 64KB argv 溢出与无 NUL 栈 shellcode"
category: pwn
source_sessions:
  - "20261224-overthewire-pwn-utumno4-exploit"
technique_ids: ["pwn/stack-overflow-16bit-truncation-nullfree-ret2shellcode"]
failure_ids: []
author: "lead"
created_at: "2026-12-24"
status: draft
confidence: medium
tags: [pwn, setuid, integer-truncation, stack-overflow, shellcode, null-free, overthewire, utumno]
applicable_when: "程序把 atoi 结果截断为 16 位检查边界，却用完整 32 位长度做 memcpy；输入来自 argv 字符串（不能含 NUL）且栈可执行/ASLR 关闭或栈地址可测"
not_applicable_when: "长度检查在完整 32 位上进行、ASLR 开启且无泄漏、栈 NX 无法绕过、argv 长度超限时；未授权目标"
---

# 经验：OverTheWire Utumno4：16 位长度截断 + 64KB argv 溢出与无 NUL 栈 shellcode

## 1. 一句话结论

当程序只检查 `atoi` 结果的低 16 位（≤0x3f）、却把完整 32 位值作为 `memcpy` 长度时，传 `65536 (0x10000)` 即可通过检查并复制 64KB，覆盖距 buffer 0xff06 字节处的 saved ret；用全非 NUL 的 payload 把 shellcode 放到 buffer 起始并 ret 回 buffer 即可读取下一关密码。

## 2. 来源与情境

- 来源会话：`20261224-overthewire-pwn-utumno4-exploit`（OverTheWire Utumno level 4，内部 D3）。
- 二进制：`/utumno/utumno4`，setuid `utumno5`，i386 ELF，non-PIE、无 canary、栈 RWE、ASLR=0。
- 关键漏洞：`atoi(argv[1])` 存 32 位，`WORD [ebp-6]` 与 `0x3f` 比较；`memcpy(ebp-0xff02, argv[2], 32位长度)`。

## 3. 适用条件

- 何时应该想到它：看到 int→short/byte 截断后检查、随后用原 int 作为拷贝长度；输入在 argv（无 NUL）；二进制栈可执行且地址可预测。
- 前提与成本：授权 wargame；单个 argv 参数 ≤ 128KB（本例 65536B 合法）；能精确复现 gdb 的 argv[0]/环境大小以固定栈地址。

## 4. 操作步骤（可复现）

1. 选 `n=65536`（低16位 0 通过 ≤0x3f）；计算 saved ret 偏移：`buf=ebp-0xff02`，ret 在 `buf+0xff06`。
2. gdb 用与真实运行相同长度的 argv[0]（如 15 字符 `/tmp/utumno4xxx`）、`env -i`、`argv[1]=65536` 和 64KB 占位参数测量 ebp/buf/源地址；确认 dest 区间与源 argv 字符串不重叠。
3. 构造 65536B 无 NUL payload：起始 33B shellcode（`xor ebx,ebx; mov bx,0x3e85; xor ecx,ecx; mov cx,0x3e85; mov al,0x46; int 0x80` 做 `setreuid(16005,16005)`；再 `execve("/bin/sh", ["/bin/sh",NULL], NULL)`，地址取 libc `/bin/sh`）；偏移 0xff06 写 buffer 地址；其余 0x90。
4. `Popen` 用 bytes 参数、`executable="/utumno/utumno4"`、`env={}`；argv[0] 与 AT_EXECFN 保持 15 字符以匹配测量；0.3s 后写 `cat /etc/utumno_pass/utumno5; exit`。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261224-overthewire-pwn-utumno4-exploit/`
- 脚本：`scripts/exploit_utumno4.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=3ca01bb0f764e5fa118bf4f557ceb558c3c03985bb10f4f066f616d17f8add0a`；登录 utumno5 `uid=16005(utumno5)`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- argv 字符串不能含 NUL：地址或 uid 中的 `0x00` 必须用 `xor reg,reg; mov reg16,imm16` 或选择无 0 字节的地址规避；若必须写 0 字节需借助 NUL 分隔的多个 argv 字符串或改用 ROP。
- 栈地址依赖 argv[0] 和 AT_EXECFN 的长度及环境变量大小；真实运行必须与 gdb 测量时保持相同长度/空环境，否则 ret 偏移地址会偏。
- gdb 实测本例 `argv[2]` 源地址 0xfffedfe7 高于目的区间末端 0xfffedf16（差 209B），因此 `memcpy` 不与源重叠；若参数布局不同需重新确认。

## 7. 迁移与练习建议

- 可迁移题型：整数截断、超长 argv 溢出、无 NUL shellcode、基于 gdb 的精确栈布局匹配。
- 推荐练习：Utumno5+（更复杂的约束/保护）；开启 ASLR 时练习先泄漏再 ret2shellcode/ROP。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-24 自检）
- 评审结论：draft
- 后续修订记录：2026-12-24 初稿（lead，OverTheWire Utumno4）
