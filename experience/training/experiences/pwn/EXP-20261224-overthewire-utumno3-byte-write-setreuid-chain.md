---
schema_version: 1
experience_id: "EXP-20261224-overthewire-utumno3-byte-write-setreuid-chain"
title: "OverTheWire Utumno3：24 次单字节栈写 + setreuid 返回链复盘"
category: pwn
source_sessions:
  - "20261223-overthewire-pwn-utumno3-exploit"
technique_ids: ["pwn/stack-byte-write-setreuid-return-chain"]
failure_ids: []
author: "lead"
created_at: "2026-12-24"
status: draft
confidence: medium
tags: [pwn, setuid, stack-byte-write, ret2libc, setreuid, dash, overthewire, utumno]
applicable_when: "setuid 程序存在有限的单字节栈任意写、ASLR 关闭或 libc 基址已知，需要绕过 dash 对 ruid!=euid 的降权"
not_applicable_when: "ASLR 未泄漏、写范围够不到返回地址/参数槽、setuid 未带 saved-uid 或不能用 libc 返回链时；未授权目标"
---

# 经验：OverTheWire Utumno3：24 次单字节栈写 + setreuid 返回链复盘

## 1. 一句话结论

程序每轮把一个字节写到 `ebp-0x20 + signed(key ^ 3j)`，24 轮恰好能覆盖返回地址和 6 个栈参数槽；用 `setreuid(16004,16004)` 同步 real/effective uid 后经 `add esp,8;ret` 调用 `system("/bin/sh")`，可避免 dash 因 `ruid!=euid` 降权并读取下一关密码。

## 2. 来源与情境

- 来源会话：`20261223-overthewire-pwn-utumno3-exploit`（OverTheWire Utumno level 3，内部 D3）。
- 二进制：`/utumno/utumno3`，setuid `utumno4`，i386 ELF，non-PIE、无 canary、栈 RWE、ASLR=0。
- 关键漏洞：main 循环最多 24 次，每轮读两字节；`buf[j] = c1 ^ (3*j)`，`c2` 写到 `[ebp-0x20 + sign_extend((int8_t)buf[j])]`。

## 3. 适用条件

- 何时应该想到它：有字节级栈任意写但负载受限；目标二进制 setuid 另一用户且 `/bin/sh -> dash`；不能直接控制栈绝对地址但 libc 地址固定。
- 前提与成本：授权 wargame；能确定 libc 基址与符号/gadget；可发送原始二进制输入并延迟交互（避开 stdio 预读）。

## 4. 操作步骤（可复现）

1. 计算目标槽位（相对 `ebp-0x20`）：saved ret `0x24..0x27`、返回后两个参数 `0x28..0x2f`、`system` 槽 `0x34..0x37`、`system` 第一参数 `0x3c..0x3f`。
2. 构造 24 轮 pair：`v=offset`，`c1 = v ^ (3*j)`，`c2 =` 目标字节。
3. 链：`main ret -> setreuid(16004) -> add esp,8;ret -> system("/bin/sh")`；`edx` 无需控制，`setreuid` 用两参数在 `ebp+12/+16`。
4. 发送 49 字节（第 49 字节结束循环），延迟 0.4s 再发 `cat /etc/utumno_pass/utumno4; exit`，捕获输出并登录验证。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261223-overthewire-pwn-utumno3-exploit/`
- 脚本：`scripts/exploit_utumno3.py`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`secret_len=10`、`flag_sha256=82a92cf38ddd69bcab28d8321f6268a260c14c367b940ac925fd869e78a18ddf`；登录 utumno4 `uid=16004(utumno4)`。
- 局限：公开 wargame 自检；无独立验证员；明文密码存本地 gitignored `.private/`。

## 6. 失效条件与反例

- 先尝试的 H1 `setuid(16004) -> system` 失败：非特权进程调用 setuid 只改 euid，ruid 仍 16003，dash 检测到后降权，`cat` 报 Permission denied。
- 若使用 `execl("/bin/sh","sh","-p",NULL)` 需额外 "-p" 字符串指针与更多写入槽，libc 中不存在现成 `-p\0`；采用 setreuid 链更省字节。
- 延迟发送命令是必要的：main 的 libc stdio 可能预读 stdin，过早发送命令会被吞掉。

## 7. 迁移与练习建议

- 可迁移题型：受限字节写、ret2libc 返回链、setuid/dash 权限保留、栈参数槽布局。
- 推荐练习：Utumno4+（不同保护/漏洞组合）；开启 ASLR 时先做信息泄漏。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-24 自检）
- 评审结论：draft
- 后续修订记录：2026-12-24 初稿（lead，OverTheWire Utumno3）
