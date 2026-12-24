---
schema_version: 1
technique_id: "pwn/stack-overflow-16bit-truncation-nullfree-ret2shellcode"
name: "16 位长度截断绕过与 argv 无 NUL 栈 shellcode 溢出"
category: pwn
subcategory: "setuid/integer-truncation/stack-overflow"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；程序只检查 atoi/int 长度的低 16 位，却把完整 32 位值传给 memcpy"
  - "输入来自 argv 字符串（不能嵌入 NUL），可发送约 64KB 参数"
  - "非 PIE、栈可执行；ASLR 关闭或栈地址可测/可泄漏"
tools: ["objdump", "gdb", "readelf", "python3", "sshpass"]
verified_on: "2026-12-24"
last_reviewed: ""
source_sessions:
  - "20261224-overthewire-pwn-utumno4-exploit"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [pwn, setuid, integer-truncation, stack-overflow, shellcode, null-free, i386, overthewire, utumno]
---

# 技巧：16 位长度截断绕过与 argv 无 NUL 栈 shellcode 溢出

## 1. 一句话说明

若程序把 `atoi`/整数长度截成 16 位做上界检查、却把原 32 位长度交给 `memcpy`，传 `0x10000`（低 16 位为 0）即可合法绕过检查并复制 64KB，覆盖远处 saved ret；把无 NUL shellcode 放在目标 buffer 起始并覆盖 ret 为 buffer 地址即可执行。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 反汇编出现 `mov WORD [..], ax` / `cmp WORD, imm` 后接 `push edx(32位)` 调用 `memcpy`；长度参数来自 argv 数字 |
| 前提 | 授权靶场；单个 argv 参数大小允许（如 64KB < MAX_ARG_STRLEN 128KB）；non-PIE/ASLR=0；栈可执行；知道 buffer 地址 |
| 失效/不适用 | 边界检查使用完整 32 位；ASLR 开启且无泄漏；栈 NX 且无 ROP；参数长度受限；未授权目标 |
| 常见误判 | 直接让 n 很大导致低 16 位 >0x3f 被拒绝；忘记 argv 字符串不能含 NUL 导致 shellcode 中 `mov reg, imm32` 含 `00` 失败；gdb 测量与真实 argv[0]/环境长度不一致导致栈地址偏移 |

## 3. 侦察与确认

1. 反汇编 main，找长度检查与 memcpy 调用：确认检查截断宽度与 memcpy 实际使用的宽度。
2. 计算目标 buffer 与 saved ret 偏移（如 `buf=ebp-0xff02` -> ret 偏移 `0xff06`）。
3. 计算合法 n：`n & 0xffff <= 0x3f` 且 `n >= ret_off+4`；本例最小 65536。
4. 用 gdb 在与真实运行一致的 argv[0] 长度、空环境、真实参数长度下测 ebp/buf；检查 dest 与源 argv 区间不重叠。
5. 构造无 NUL shellcode 和地址；编写 Popen 以 bytes 参数运行，延迟发送 shell 命令。

## 4. 步骤（最小可复现）

1. 生成 shellcode：需要设置 32 位常量时用 `xor r32,r32; mov r16,imm16`（如 `31 db 66 bb 85 3e`）避免 `0x00`；libc 固定时可直接 `mov ebx, binsh`（确认地址四字节非零）。
2. `payload = 0x90 * 65536`；`payload[:len(sc)] = sc`；`payload[0xff06:0xff0a] = p32(BUF)`；断言 `b"\x00" not in payload`。
3. 启动方式（示例）：
   ```python
   Popen([b"/tmp/utumno4xxx", b"65536", payload],
         executable=b"/utumno/utumno4", env={}, stdin=PIPE, stdout=PIPE)
   ```
   其中 `/tmp/utumno4xxx` 与 `/utumno/utumno4` 同为 15 字符，用于匹配 gdb 布局；真实运行时 AT_EXECFN 长度也一致。
4. 延迟 0.3s 写入 `cat /etc/utumno_pass/<next>; exit\n`，捕获输出并计算 SHA-256。

## 5. 验证方法

- 成功：shell 弹出后 `id` 显示目标 uid（如 16005），读取下一关密码成功（out_len=11，strip 后 10 字节），hash 稳定。
- 失败典型：`exit(1)`（低16位超限）；SIGSEGV（栈地址不匹配/有 NUL）；Permission denied（shellcode 未 setreuid 导致 dash 降权）；`Argument list too long`（参数超过 MAX_ARG_STRLEN）。
- 证据强度：OverTheWire Utumno level 4 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：若栈 NX，可用同一超长溢出做 ROP；若 ASLR 开启，可先用 `%p`/输出泄漏或爆破；若必须写入 0 字节，可利用多个 argv 字符串间的 NUL 分隔符或引用已有零值后 memcpy。
- 防护：使用完整宽度检查长度、限制参数大小、栈 NX、ASLR、canary。
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-24
- 来源会话：`20261224-overthewire-pwn-utumno4-exploit`
- 关键数据：buf=0xfffddf16、ret_off=0xff06、libc `/bin/sh`=0xf7f38167；`secret_len=10`；`flag_sha256=3ca01bb0f764e5fa118bf4f557ceb558c3c03985bb10f4f066f616d17f8add0a`；登录 `utumno5` `uid=16005`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-utumno-4/utumno4`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261224-overthewire-utumno4-truncation-overflow-shellcode`
- 相关技巧：`pwn/stack-byte-write-setreuid-return-chain`
- 变更：2026-12-24 初稿（lead，OverTheWire Utumno4）
