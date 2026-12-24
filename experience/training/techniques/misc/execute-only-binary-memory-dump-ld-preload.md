---
schema_version: 1
technique_id: "misc/execute-only-binary-memory-dump-ld-preload"
name: "用 LD_PRELOAD 构造函数 dump execute-only 二进制自身内存镜像"
category: misc
subcategory: "linux/execute-only-binary-read"
status: draft
confidence: medium
prerequisites:
  - "公开授权 wargame/自建靶场；目标为 execute-only 二进制（无可读权限、不能直接 cat/cp/objdump）"
  - "目标不是 setuid（AT_SECURE=false）以便 LD_PRELOAD 生效；或允许其它进程注入/调试"
  - "二进制已映射到进程内存，可按已知/从 maps 读取的地址区间 write 出来"
tools: ["gcc -m32", "LD_PRELOAD", "strings", "sshpass"]
verified_on: "2026-12-22"
last_reviewed: ""
source_sessions:
  - "20261222-overthewire-misc-utumno0-execute-only-memory-dump"
references:
  - "https://overthewire.org/wargames/utumno/"
tags: [misc, reverse, linux, execute-only, ld-preload, memory-dump, overthewire, utumno]
---

# 技巧：用 LD_PRELOAD 构造函数 dump execute-only 二进制自身内存镜像

## 1. 一句话说明

当二进制仅有执行权限（`---x--x---`，不能 `cat`/`cp`/`objdump`）且非 setuid 时，可编译一个 32/64 位 `LD_PRELOAD` 共享库，其 `__attribute__((constructor))` 在目标进程启动早期运行，直接把目标已映射的内存区间（从 `/proc/self/maps` 或固定基址）`write()` 到 `/tmp` 文件，再用 `strings/objdump` 分析镜像。

## 2. 适用与失效条件

| 维度 | 内容 |
|---|---|
| 适用信号 | 目标文件 mode 只有 x 位、`open`/`cat` 返回 EACCES；可执行并快速退出；程序行为固定（如只打印提示） |
| 前提 | 公开授权 wargame/自建靶场；LD_PRELOAD 未被忽略（非 setuid 或未 `AT_SECURE`）；知道映射基址或可在构造函数中解析 `/proc/self/maps` |
| 失效/不适用 | 目标为 setuid/setgid（加载器忽略 LD_PRELOAD，AT_SECURE 生效）；内核/容器禁止 ptrace/注入；目标静态链接（但仍可写构造函数？静态链接不加载 .so）；架构不匹配 |
| 常见误判 | 直接 `LD_PRELOAD` 运行 setuid 版本（如 `*_hard`）不会加载自定义库；在构造函数里读 `/proc/self/mem` 可能因时机/实现返回空，直接 `write` 已知映射地址更简单；忘记按 32/64 位编译匹配共享库 |

## 3. 侦察与确认

1. `ls -l`/`stat` 确认文件权限 execute-only、是否 setuid/setgid；选择非 setuid 可执行版本（如 `utumno0` 而非 `utumno0_hard`）；
2. 运行 + `strace -e trace=write` 看行为与输出；确认可能密码在程序映像内；
3. `gcc -m32 -shared -fPIC` 测试能编译同架构共享库；
4. 非 PIE 二进制基址通常 0x08048000（32 位）；PIE 则需在构造函数中解析 `/proc/self/maps` 找映射区间。

## 4. 步骤（最小可复现）

```c
#include <fcntl.h>
#include <unistd.h>
__attribute__((constructor)) static void ctor(void) {
    int out = open("/tmp/ut0_dump.bin", O_WRONLY|O_CREAT|O_TRUNC, 0644);
    if (out >= 0) { write(out, (void*)0x08048000, 0x4000); close(out); }
}
```

1. `gcc -m32 -shared -fPIC dump.c -o /tmp/dump0pre.so`；
2. `LD_PRELOAD=/tmp/dump0pre.so /utumno/utumno0 >/dev/null`；
3. `strings -n 4 /tmp/ut0_dump.bin` 找 `password:` 等字段；
4. 验证凭据登录下一关；明文仅存本地 gitignored 文件并记录其 SHA-256。

## 5. 验证方法

- 成功：dump 文件大小等于映射区间（本例 16384 字节）；`strings` 出现隐藏密码字段；用该密码登录 `utumno1`（`uid=16001`）。
- 失败典型：`.so` 未加载（构造函数无效果）、输出 dump 0 字节（地址错/静态链接）、访问拒绝（setuid 目标忽略 preload）。
- 证据强度：OverTheWire Utumno level 0 公开 wargame 实测（自检无独立验证员）。

## 6. 变体与边界

- 变体：PIE 时在构造函数解析 `/proc/self/maps`；`/proc/self/mem` pread；`dl_iterate_phdr`；`process_vm_readv`（需权限）。
- 防护：setuid/setgid + `AT_SECURE` 忽略 LD_PRELOAD；禁止非特权注入/挂载 noexec；只提供静态链接。
- 合规：仅用于公开授权 wargame/自建教学环境。

## 7. 证据

- `verified_on`：2026-12-22
- 来源会话：`20261222-overthewire-misc-utumno0-execute-only-memory-dump`
- 关键数据：dump 16384 bytes；`secret_len=10`；`flag_sha256=264d2d71df66ac361df74f21819aaa7f4bea340ccd83d582684e61a89bcf53c4`；登录 utumno1 返回 `uid=16001(utumno1)`。
- 本地 raw 未保存（execute-only 文件只在远端；dump 不在库中）。

## 8. 相关条目与变更记录

- 相关经验：`EXP-20261222-overthewire-utumno0-execute-only`
- 相关技巧：`pwn/stack-8byte-shellcode-argv-loader`
- 变更：2026-12-22 初稿（lead，OverTheWire Utumno0）
