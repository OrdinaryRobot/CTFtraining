---
schema_version: 1
technique_id: "pwn/stack-byte-write-setreuid-return-chain"
name: "受限单字节栈写 + setreuid 返回链绕过 dash setuid 降权"
category: pwn
subcategory: "setuid/byte-write/ret2libc"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；setuid 二进制 ruid != euid 且 /bin/sh 为 dash"
  - "存在可覆盖返回地址与栈参数槽的有限字节写（如 24 次单字节写）"
  - "non-PIE 且 ASLR 关闭，或已泄漏 libc 基址；可获取 system/setreuid/字符串/gadget 地址"
tools: ["objdump", "gdb", "readelf", "python3", "sshpass"]
verified_on: "2026-12-24"
last_reviewed: ""
source_sessions:
  - "20261223-overthewire-pwn-utumno3-exploit"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [pwn, setuid, stack-byte-write, ret2libc, setreuid, dash, i386, overthewire, utumno]
---

# 技巧：受限单字节栈写 + setreuid 返回链绕过 dash setuid 降权

## 1. 一句话说明

setuid 二进制启动时 ruid=原用户、euid=目标用户；dash 检测到 `euid != ruid` 会主动降权。用有限字节写构造 `setreuid(euid,euid)` 同步两个 uid，再经 `add esp,8;ret` 等栈跳过 gadget 调用 `system("/bin/sh")`，shell 就能保留目标 euid。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 漏洞是逐字节或有限次数栈任意写；可以触及 saved ret 与后续参数槽；setuid 程序 `/bin/sh` 是 dash；ASLR 关闭或 libc 可泄漏 |
| 前提 | 授权靶场；知道 libc 基址/Symbol 与 `add esp,8;ret` 类 gadget；能够精确发送二进制字节并延迟交互 |
| 失效/不适用 | ASLR 未绕过、写范围到不了参数槽、setuid 无 saved-uid（setreuid 会 EPERM）、需要多参数但字节槽不够、未授权目标 |
| 常见误判 | 以为 `setuid(euid)` 能同步 ruid；实际上非特权 setuid 只能改 euid，dash 仍降权。应使用 `setreuid(euid,euid)` 或 `setresuid`。 |

## 3. 侦察与确认

1. 反汇编确认字节写目标公式与 `j` 范围，列出所有可写偏移（相对 `ebp` 或固定缓冲）。
2. 用 gdb 确认 main 返回时 `[ebp+4]=saved ret`、`[ebp+8]=argc`、`[ebp+12]=argv`、`[ebp+16]=envp`、后续参数槽。
3. 确认 `cat /proc/sys/kernel/randomize_va_space` 与二进制 non-PIE；在 gdb 中取 libc base、`setreuid`、`system`、`"/bin/sh"` 地址和 `add esp,8;ret` 等 gadget。
4. 先拷贝非 setuid 副本做链测试（只验证 ret/gadget/system），再打真实 setuid 二进制验证权限。

## 4. 步骤（最小可复现）

1. 规划槽位（示例相对 `ebp-0x20`）：`0x24..0x27=setreuid`、`0x28..0x2b=gadget`、`0x2c..0x2f=ruid`、`0x30..0x33=euid`、`0x34..0x37=system`、`0x3c..0x3f="/bin/sh"`。
2. 对每个偏移 `off` 和待写字节 `b`，若输入变换为 `buf[j] = c1 ^ (3*j)`，则 `c1 = off ^ (3*j)`，`c2=b`。
3. 发送恰好能结束循环的字节数（如 49B：48B pairs + 1B 让 `j` 超过循环上限），等待 0.3–0.5s 后再向 stdin 写入 `cat /etc/utumno_pass/<next>; exit\n`，避免 stdio 预读吞掉命令。
4. 捕获输出、计算 SHA-256，用捕获密码登录下一关验证。

## 5. 验证方法

- 成功：shell 下 `id` 显示 uid=euid=目标用户（如 16004），读取下一关密码成功；输出除换行 10 字节，hash 稳定。
- 失败典型：shell 弹出但读取 Permission denied（用了 setuid 而非 setreuid）；`execl` 链缺 "-p" 字符串；命令未被 shell 读到（发送过早被 stdio 预读）。
- 证据强度：OverTheWire Utumno level 3 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：若 libc 有现成 `-p` 字符串可用 `execl("/bin/sh","sh","-p",NULL)`；若多一个栈地址泄漏或可写槽更多，可直接 execve 自建 argv。
- 防护：不要赋予不必要的 setuid 位；使用 `no_new_privs`/seccomp；ASLR 开启会增加前置泄漏难度；代码层对栈写入做边界检查。
- 合规：仅用于公开授权 wargame/自建教学靶场。

## 7. 证据

- `verified_on`：2026-12-24
- 来源会话：`20261223-overthewire-pwn-utumno3-exploit`
- 关键数据：libc base 0xf7d6d000、setreuid 0xf7e957b0、system 0xf7dc0ce0、binsh 0xf7f38167、gadget 0xf7daa055；`secret_len=10`；`flag_sha256=82a92cf38ddd69bcab28d8321f6268a260c14c367b940ac925fd869e78a18ddf`；登录 `utumno4` `uid=16004`。
- 本地 binary：`memory/data/raw/train/pwn/overthewire-utumno-3/utumno3`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261224-overthewire-utumno3-byte-write-setreuid-chain`
- 相关技巧：`pwn/setuid-input-transform-invert-pty-shell`
- 变更：2026-12-24 初稿（lead，OverTheWire Utumno3）
