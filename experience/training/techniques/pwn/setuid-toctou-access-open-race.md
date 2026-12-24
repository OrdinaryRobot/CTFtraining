---
schema_version: 1
technique_id: "pwn/setuid-toctou-access-open-race"
name: "setuid 程序的 access→open TOCTOU 文件竞争"
category: pwn
subcategory: "setuid/race-condition"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame / 自建靶场；有 setuid 二进制及可分析源码/反汇编"
  - "程序先用 real UID 做 access()/stat() 检查，再 setuid/euid 或直接用固定路径 open()/read()"
  - "路径位于可写目录（如 /tmp）且竞争窗口可控"
tools: ["objdump", "gdb", "python3", "sshpass"]
verified_on: "2026-12-21"
last_reviewed: ""
source_sessions:
  - "20261221-overthewire-pwn-maze0-toctou-race"
references:
  - "https://overthewire.org/wargames/maze/"
tags: [pwn, setuid, toctou, race-condition, linux, overthewire, maze]
---

# 技巧：setuid 程序的 access→open TOCTOU 文件竞争

## 1. 一句话说明

当 setuid 程序先用 real UID 对固定路径做 `access()` 检查、通过后再切换 euid 并 `open()` 同一路径时，可以在两次调用之间把路径从“自己可读的普通文件”替换为“指向高权限目标文件的符号链接”，让 `open()` 以高权限读到目标内容。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 反汇编出现 `access(path, R_OK)` + `setresuid(geteuid(),...)` + `open(path,...)`；路径在 `/tmp` 等可写目录且写死 |
| 前提 | 公开授权 wargame/自建靶场；可高频执行目标程序；路径无 `O_NOFOLLOW`/`openat` 等保护 |
| 失效/不适用 | 使用 `O_NOFOLLOW`、`fstat` 后基于 fd 操作、把文件提前打开/校验、路径不可控或权限检查与使用在同一 fd/目录下完成 |
| 常见误判 | 程序固定 `write` 长度把 NUL padding 一起写出（如 read 11 字节、write 19 字节），直接 strip 会得到错误哈希/长度；需按 NUL/换行截断后再验证 |

## 3. 侦察与确认

1. `file` / `checksec` 确认 setuid、架构、保护；`objdump -d -M intel` 或 gdb 看主逻辑；
2. 标记 `access`、`geteuid`、`setresuid`、`open`、`read`、`write` 的调用顺序与参数路径；
3. 以低权限用户检查目标文件权限（如 `/etc/maze_pass/maze1` 为 0400 maze1）与临时路径是否存在；
4. 基线运行确认：路径不存在时无输出；创建普通文件只会回显自己写入的内容。

## 4. 步骤（最小可复现）

1. 在目标机器（或本地 setuid 自建靶场）启动一个 racer：循环执行
   - 创建 mode 0644 空文件（让 `access(R_OK)` 以 real uid 通过）；
   - unlink 后 symlink 到高权限目标文件；
2. 主循环反复执行 setuid 程序并捕获 stdout；
3. 命中时输出可能是 `密码 + NUL padding`，按 `split(b"\x00")[0].strip()` 清理再算 SHA-256；
4. 用捕获到的凭据登录下一级/验证目标文件可读性；明文只保存本地 gitignored 路径。

```python
# 关键竞争切换（节选）
os.close(os.open(PATH, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644))
os.unlink(PATH)
os.symlink(TARGET, PATH)
```

## 5. 验证方法

- 成功：程序 stdout 出现目标文件内容（如 10 字节密码），SHA-256 稳定；用该密码登录/读取下一级成功。
- 失败典型：始终无输出（窗口未命中）、`access` 返回失败、程序使用 `O_NOFOLLOW`/不跟随符号链接、权限不允许。
- 证据强度：OverTheWire Maze level 0 公开 wargame 实测（try=247 命中、登录 maze1 成功）；自检无独立验证员。

## 6. 变体与边界

- 变体：单线程 vs 多线程 racer、FIFO/rename 交换、利用 inotify/ptrace 精确卡窗口、多级 setuid 链；
- 防护：`O_NOFOLLOW`、先 open 后 fstat、使用 fd 操作、把临时文件放在不可控目录、`protected_symlinks`；
- 合规：仅用于公开授权 wargame（OverTheWire 等）/自建靶场。

## 7. 证据

- `verified_on`：2026-12-21
- 来源会话：`20261221-overthewire-pwn-maze0-toctou-race`
- 关键数据：`FOUND_AT_TRY=247`、`secret_len=10`、`flag_sha256=fbd16e43fd5cdc92dca6644415a069c067fcec8131a3cb175e823f54d08d3098`；登录 `maze1` 返回 `uid=15001(maze1)`。
- 本地二进制副本：`memory/data/raw/train/pwn/overthewire-maze-0/maze0`（gitignored）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261221-overthewire-maze0-toctou`
- 相关技巧：无
- 变更：2026-12-21 初稿（lead，OverTheWire Maze0）
