# OverTheWire Utumno 0–5（Pwn/Misc）全系列题解

- **题目**：OverTheWire Utumno wargame（`utumno.labs.overthewire.org:2227`，SSH）
- **类型**：Pwn / Linux 提权 / 二进制利用
- **关卡**：utumno0 → utumno6（共 6 关，utumno6 为终点账号）
- **难度**：D2–D3
- **结果**：6 关全部打通（密码 SHA-256 入库，明文仅本地 `.private/`）

---

## 0. 一句话总览

| 关卡 | 漏洞类型 | 核心技巧 |
|---|---|---|
| utumno0 | 仅可执行文件 | LD_PRELOAD 构造函数内存 dump |
| utumno1 | 文件名当 shellcode | `sh_` 前缀触发 mmap 执行 |
| utumno2 | argc 绕过 + 栈溢出 | 空 argv[0] + envp[8] 放 payload |
| utumno3 | 24 次任意字节写 | 精心排布返回链调 setreuid+system |
| utumno4 | 整数截断溢出 | `0x10000` 绕过 `<=0x3f` 检查 |
| utumno5 | argv/envp 经典栈溢出 | strncpy 盖返回地址 + 谨慎 shellcode |

> 密码哈希（按关顺序）：`264d2d71…` → `8380e8bb…` → `64b95445…` → `82a92cf3…` → `3ca01bb0…` → `0eca3a23…`

---

## 1. utumno0：仅可执行内存镜像 dump

**现象**：二进制 `chmod` 成 execute-only（`--x--x--x`），无法 `strings`/`objdump` 直接看。

**利用**：写一个共享库，构造函数里把已映射的 `0x08048000..0x0804c000` 直接 `write` 到 `/tmp/ut0_dump.bin`：

```c
__attribute__((constructor))
void dump(void) {
    int fd = open("/tmp/ut0_dump.bin", O_WRONLY|O_CREAT|O_TRUNC, 0644);
    write(fd, (void*)0x08048000, 0x4000);
    close(fd);
}
```

`LD_PRELOAD=./dump.so /utumno/utumno0` 后，对 dump 出的镜像跑 `strings`，`.rodata` 里就有 password。

| 生僻词 | 含义 |
|---|---|
| execute-only | 只给执行权限不给读权限的文件模式 |
| LD_PRELOAD | 启动时优先加载的共享库环境变量 |
| constructor | 共享库加载即自动执行的函数 |
| .rodata | 只读数据段，常量字符串住这里 |

---

## 2. utumno1：文件名即 shellcode

**漏洞**：扫描 `argv[1]` 目录，文件名前 3 字节为 `sh_` 时，把后缀 `strncpy` 进 `mmap` 的 RWX 页，并把 mmap 地址**写进自己的返回地址**——返回后直接执行文件名内容。

**利用**：造一个目录，文件名 = `sh_` + 82 字节无 NUL/无斜杠 shellcode + NOP 垫到 0x60 + 编码路径 `|etc|utumno_pass|utumno2`。shellcode 把 `|` 改写成 `/`（用 `0x30-1` 生成 0x2f，避免字面斜杠）再 open/read/write。

| 生僻词 | 含义 |
|---|---|
| mmap | 把内存映射出来，可申请 RWX 页 |
| NOP pad | 空指令垫片，滑到目标偏移 |
| 0x2f | ASCII `/` 的十六进制 |

---

## 3. utumno2：argc 绕过 + 环境变量溢出

**漏洞**：`argc==1 && argv[0]==""` 可绕过参数个数检查；随后 `strcpy(buf[12], argv[10])` 栈溢出。由于 `argv[1]` 是 NULL，`argv[10]` 实际就是 `envp[8]`。

**利用**：C 启动器 `execve` 时 `argv=[""]`，把 124 字节 payload 放第 9 个环境变量：

```
16B padding + ret(栈上 buf+0x14) + 51B shellcode + NOP 到 0x50 + /etc/utumno_pass/utumno3
```

ASLR=0，gdb 量出 `buf=0xffffdd5c`，shellcode 用 esp 相对寻址取路径。

| 生僻词 | 含义 |
|---|---|
| envp | 环境变量指针数组，跟在 argv 后面 |
| 栈溢出 | 写超出缓冲区，盖掉返回地址 |
| esp 相对 | 用栈指针偏移取数据，避免绝对地址含 NUL |

---

## 4. utumno3：24 次任意字节写构造调用链

**漏洞**：循环 24 次读字节对，`buf[j]=c1^(3*j)`，`c2` 写到 `ebp-0x20+signed(buf[j])`——等于 24 次**单字节任意写**（相对 ebp）。

**利用**：libc 固定（`0xf7d6d000`），在栈上摆好返回链：

| 偏移 | 写入 |
|---|---|
| 0x24..0x37 | saved ret = `setreuid` |
| 0x3c..0x3f | `ebp+8` = `add esp,8; ret`（gadget） |
| ebp+12/16 | `16004`（uid） |
| ebp+20 | `system` |
| ebp+28 | `"/bin/sh"` 字符串地址 |

`main` 返回后：`setreuid(16004,16004)` → gadget 跳过两个残留参数 → `system("/bin/sh")`。第 49 字节故意消耗循环条件再发命令，避开 stdio 预读。

| 生僻词 | 含义 |
|---|---|
| gadget | ROP 里一小段“以 ret 结尾”的现成指令 |
| setreuid | 同时设置 real/effective uid |
| 返回链 | 连续布置的返回地址序列，形成 ROP |

---

## 5. utumno4：整数截断绕过长度检查

**漏洞**：`atoi(argv[1])` 的结果只检查**低 16 位（WORD）** 是否 `<=0x3f`，`memcpy` 却用完整 32 位长度。

**利用**：传 `n=0x10000`（低 16 位 = 0，骗过检查；全值 = 65536），把 65536 字节 payload 拷进 `buf=ebp-0xff02`，一路盖到 saved ret（偏移 `0xff06`）。

payload 全非 NUL：
- 起始 33 字节 shellcode：`setreuid(16005,16005)`（用 16 位寄存器写法避免 0 字节）→ `execve("/bin/sh")`；
- 偏移 `0xff06` 写 `buf` 地址 `0xfffddf16`（gdb 实测）。

| 生僻词 | 含义 |
|---|---|
| WORD | 这里指 16 位无符号整数 |
| atoi | 字符串转 int |
| 截断漏洞 | 用窄类型检查、宽类型拷贝导致的绕过 |

---

## 6. utumno5：strncpy 溢出 + xor eax 修正

**漏洞**：`argc=1 && argv[0]==""` 时 `argv[10]=envp[8]`；`hihi` 对长串 `strncpy(buf[12], p, 20)` 盖掉 saved EBP/ret（ret 在偏移 16）。

**利用**：55 字节 payload：`16*'A' + p32(0xffffdfc4) + 35B shellcode`。shellcode 必须**先 `xor eax,eax` 再 `setreuid`**——`hihi` 返回不保证 `eax=0`，第一次漏了这步导致 `setreuid` 失败。

| 生僻词 | 含义 |
|---|---|
| saved EBP | 栈上保存的上一帧基址指针 |
| strncpy | 有上限拷贝，但上限可被参数控制 |
| xor eax,eax | 把 eax 清零的常用无 NUL 写法 |

---

## 7. 通关心得

1. **Utumno 比 Maze 更偏“纯二进制”**：漏洞都在输入解析/内存写，没有 TOCTOU 这种 OS 语义题。
2. **同一招反复用**：argv/envp 布局 + 无 NUL shellcode 是 1/2/5 三关的共同骨架，吃透一次就通一串。
3. **先固定环境再算地址**：ASLR=0 + 固定 libc 让所有地址可预算；真打 ASLR 环境要另配泄漏（见 ret2libc 题解）。
4. **细节决定成败**：`xor eax,eax`、stdio 预读、路径斜杠编码——每一处都是“exp 跑了但没回显”的高频坑。
