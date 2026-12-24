---
schema_version: 1
experience_id: "EXP-20261222-selflab-aslr-leak-ret2libc"
title: "合成 ASLR 靶场：格式串泄漏 libc 与实际 ret2libc 复盘"
category: pwn
source_sessions:
  - "20261222-selflab-pwn-aslr-leak-ret2libc"
technique_ids: ["pwn/aslr-format-leak-ret2libc-amd64"]
failure_ids: []
author: "lead"
created_at: "2026-12-22"
status: draft
confidence: medium
tags: [pwn, aslr, format-string, leak, ret2libc, synthetic]
applicable_when: "ASLR 开启且存在信息泄漏 + 栈溢出/控制流劫持的二进制"
not_applicable_when: "无可用泄漏、CET/Shadow Stack 阻断 ROP、输出被过滤看不到泄漏时"
---

# 经验：合成 ASLR 靶场：格式串泄漏 libc 与实际 ret2libc 复盘

## 1. 一句话结论

ASLR 打开时不要硬编码 libc 地址：用 `%23$p` 泄漏 libc 返回地址（相对 base 偏移固定 0x2a1ca），计算 base 后用 `ret` 对齐 + `pop rdi; ret` + `system(CMD)` 完成 ret2libc；pwntools 64 位记得设置 `context.arch="amd64"`。

## 2. 来源与情境

- 来源会话：`20261222-selflab-pwn-aslr-leak-ret2libc`（synthetic 自建靶场，D3，授权远程 lab，ASLR=2）。
- 二进制：`aslr_lab`，64 位 non-PIE，无 canary，NX enabled，Partial RELRO。
- 关键点：`printf(buf)` 格式串泄漏；`read(0, buf, 0x100)` 溢出 128 字节 buffer；返回偏移 0x88；`%23$p` 泄漏 libc+0x2a1ca。

## 3. 适用条件

- 何时应该想到它：ASLR 开启但存在本地/格式串泄漏，且能控制栈返回地址。
- 前提与成本：授权靶场；能离线诊断泄漏偏移（通过本地 `/proc/pid/maps` 一次）；能加载目标 libc。

## 4. 操作步骤（可复现）

1. 多次采样格式索引并对照 `/proc/<pid>/maps` 计算相对 libc base 的稳定偏移；
2. 脚本设置 `context.arch="amd64"`；`libc_base = leak - 0x2a1ca`；`libc.address = libc_base`；
3. `payload = b"A"*0x88 + p64(ret) + p64(pop_rdi) + p64(CMD) + p64(system)`；
4. 捕获输出、计算 flag SHA-256 并与预期比对。

## 5. 证据

- 会话：`memory/training/sessions/2026/12/20261222-selflab-pwn-aslr-leak-ret2libc/`
- 脚本：`scripts/exploit_aslr_lab.py`、`scripts/aslr_lab.c`；证据：`artifacts/attempts.md`、`tool-log.jsonl`。
- 结果：`leak=0x75f90e02a1ca`、`libc_base=0x75f90e000000`；`flag_sha256=905a54590d76e22be040fb0592e50a0d5c968bf7e49f06a65b027717663999cc`；`matches_expected=True`。
- 局限：synthetic 自建靶场，非真实赛题；自检无独立验证员，不计入正式指标。

## 6. 失效条件与反例

- 泄漏索引选错或目标 libc 版本变化会算错 base；
- 若忘记 `context.arch="amd64"`，pwntools ROP 打包 32 位溢出报错；
- 未加 `ret` 对齐时 `system` 内 movaps 可能崩溃。

## 7. 迁移与练习建议

- 可迁移题型：ASLR 下的格式串泄漏、ret2libc、ROP 链构造。
- 推荐练习：PIE 下的代码段/栈泄漏、`__libc_csu_init` 与 SROP 变体。

## 8. 评审

- 评审人/日期：待独立复核（2026-12-22 自检）
- 评审结论：draft
- 后续修订记录：2026-12-22 初稿（lead，synthetic lab）
