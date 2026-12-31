# OverTheWire Maze 0–8（Pwn）全系列题解

- **题目**：OverTheWire Maze wargame（`maze.labs.overthewire.org:2225`，SSH）
- **类型**：Pwn / Linux 提权 / 二进制利用
- **关卡**：maze0 → maze9（共 9 关，maze9 为终点账号）
- **难度**：每关约 D4（Maze 官方 5/10）
- **结果**：9 关全部打通，每关拿到下一关 10 字节 SSH 密码（明文只存本地 `.private/`，仓库只留 SHA-256）
- **打法**：DeepSeek Harness 逆向 + 本地写 exp，远程 lab 验证

---

## 0. 一句话总览

| 关卡 | 漏洞类型 | 核心技巧 |
|---|---|---|
| maze0 | TOCTOU 文件竞争 | access→open 之间换符号链接 |
| maze1 | 劫持相对路径动态库 | 自造 `./libc.so.4` 带构造函数 |
| maze2 | 栈上执行 8 字节限制 | 8 字节跳板 + argv[0] 放长 shellcode |
| maze3 | 自解密代码 + 口令门 | argv[1] 放魔法数 `dec03713` 进 shell |
| maze4 | 迷你 ELF 校验器 | 122 字节合法 ELF32 塞 shellcode |
| maze5 | 字符变换 + ptrace | 反推 key，pty 交互喂 shell |
| maze6 | 栈溢出 + fake FILE | 伪 `_IO_FILE` 改写 `exit@GOT` |
| maze7 | ELF 头可控读长度 | 伪造 section 头造成栈溢出 |
| maze8 | 格式串 | `%hhn` 改 `strlen@GOT` 为 `system` |

> 密码哈希（SHA-256，按关顺序）：
> `fbd16e43…` → `04393b43…` → `ede0a022…` → `45e88ff5…` → `ef44bee8…` → `d13f01c8…` → `d83b053c…` → `4df5d405…` → `5b38a9b4…`

---

## 1. maze0：setuid TOCTOU 竞争

**漏洞**：`access('/tmp/128ecf…', R_OK)` 用**真实 uid**（maze0）检查可读后，`setresuid` 提权到 maze1，再 `open` 同一路径。检查与打开之间存在时间窗。

**利用**：两个线程高频切换该路径——一忽儿是可读普通文件（骗过 access），一忽儿是指向 `/etc/maze_pass/maze1` 的符号链接（让 open 以 euid=maze1 读到密码）。反复执行 `/maze/maze0` 直到命中。

```python
# 核心竞争循环（简化）
while not found:
    os.remove(path); open(path,'w').write('x')   # 普通文件
    os.remove(path); os.symlink(target, path)    # 换成软链
```

第 247 次尝试命中，输出 trim 掉 NUL 后得 10 字节密码。

| 生僻词 | 含义 |
|---|---|
| TOCTOU | Time-of-Check to Time-of-Use，检查与使用之间的竞争窗口 |
| setresuid | 同时设置 real/effective/saved uid 的系统调用 |
| euid | effective uid，决定进程“当前”权限 |

---

## 2. maze1：相对路径动态库劫持

**漏洞**：`maze1` 的 `DT_NEEDED`（动态链接器还要加载哪个库的清单）里写着 `./libc.so.4`——按**当前工作目录**加载。

**利用**：编译一个 32 位假 `libc.so.4`，在 `DT_INIT`（库被加载时自动执行的初始化函数）里直接 `open/read/write /etc/maze_pass/maze2`。放到 `/tmp/maze1work/`，在该目录下运行 `/maze/maze1` 即可。

输出是「密码 + Hello World!」拼接，在 `Hello World!` 处截断。

| 生僻词 | 含义 |
|---|---|
| DT_NEEDED | ELF 动态段中记录的依赖库名 |
| DT_INIT | 共享库加载完成后的初始化入口 |
| libc | Linux 标准 C 库，这里只是被冒名顶替的文件名 |

---

## 3. maze2：8 字节跳板 + argv shellcode

**漏洞**：`strncpy` 把 `argv[1]` 前 8 字节拷进**可执行栈**缓冲区并 `call` 之。只能放 8 字节指令。

**利用**：
1. 8 字节 loader：`mov eax,[esp+4]; jmp dword [eax]` —— 取栈上保存的 argv 指针，跳进 `argv[0]`。
2. 完整 shellcode（open/read/write 密码文件）放 `argv[0]`，loader + 路径放 `argv[1]`。
3. `os.execve` 启动，避免 libc 改写参数。

| 生僻词 | 含义 |
|---|---|
| shellcode | 一段被注入执行的机器指令 |
| execve | 直接替换进程映像的系统调用 |
| null-free | 不含 0x00 字节，防止字符串函数截断 |

---

## 4. maze3：自解密 + 魔法数后门

**漏洞**：`argc != 1` 时把文本段改 RWX，用常量 `0x12345678` XOR 解密一段代码；解密后校验 `argv[1]` 首个 dword 是否为 `0x1337c0de`，通过则 `setreuid(maze4)` 并 `execve('//bin//sh')`。

**利用**：把 `0x1337c0de` 按小端写成字符串 `dec03713` 作为 argv[1]，拿到 shell 后 `cat /etc/maze_pass/maze4`。

| 生僻词 | 含义 |
|---|---|
| RWX | 可读可写可执行的内存页 |
| dword | 4 字节（double word） |
| 小端 | 低字节存低地址；`0x1337c0de` 内存序为 `de c0 37 13` |

---

## 5. maze4：122 字节迷你 ELF

**漏洞**：程序读入 `argv[1]` 指向的文件，校验：`p_paddr == e_ident[7] * e_ident[8]`、文件大小 ≤ 123，通过则 `execv` 它。

**利用**：手写 122 字节 ELF32：
- `e_ident[7] = e_ident[8] = 0`，于是要求 `p_paddr = 0`；
- 一个 `PT_LOAD` 把自己映射到 `0x8048000`；
- 入口 `0x8048054` 放 38 字节 shellcode：`setreuid(15005,15005)` + `execve('//bin//sh')`。

上传后喂 `cat /etc/maze_pass/maze5; exit`。

| 生僻词 | 含义 |
|---|---|
| ELF32 | 32 位可执行文件格式 |
| Phdr / PT_LOAD | 程序头 / 加载段，告诉内核怎么映射文件 |
| p_paddr | 程序头里的物理地址字段（这里当校验数用） |

---

## 6. maze5：字符变换校验 + ptrace

**漏洞**：`foo()` 检查——给定 `init='printlol'`，对 i=0..7 计算 `buf[i] = init[i] - (2*i + username[i] - 0x41)`，要求 `key[i] == buf[i]`。另有 `PTRACE_TRACEME` 反调试（被跟踪则失败）。通过后 `setreuid(geteuid,geteuid)` + `system('/bin/sh')`。

**利用**：取 `username = 'AAAAAAAA'` 反推得 `key = 'ppehlbc^'`。用 `pty.fork` 起伪终端交互（避免 stdio 把后面的命令预读进 scanf 缓冲），先输 username/key，再 `cat /etc/maze_pass/maze6`。

| 生僻词 | 含义 |
|---|---|
| ptrace | 进程跟踪/调试系统调用，常被用来反调试 |
| PTY | 伪终端，模拟真实 tty 的交互通道 |
| scanf 预读 | scanf 会多读入缓冲，导致后续命令被吃掉 |

---

## 7. maze6：fake FILE 改写 exit@GOT

**漏洞**：栈溢出可覆盖 `FILE *fp` 与 argv 指针；`fprintf` 用可控的 `fp` 输出。

**利用**（一气呵成）：
1. 伪造 `_IO_FILE`：`_flags=0x8000`，`_IO_write_base/_IO_write_ptr` 指向 `exit@GOT`，`vtable` 用 libc 的 `_IO_file_jumps`，`lock` 指向 buffer 里的零区；
2. 改 argv 指针，让 `%s` 把**栈上 shellcode 的地址**（4 字节）写进 `exit@GOT`；
3. `memfrob` 会把数据 XOR `0x2a`，所以 argv[2] 预先 XOR 编码；
4. `main` 调 `exit@plt` → 跳到 shellcode → 读 maze7 密码。

| 生僻词 | 含义 |
|---|---|
| GOT/PLT | 全局偏移表/过程链接表，延迟绑定函数地址的地方 |
| _IO_FILE | glibc 里文件流结构体，vtable 劫持的经典目标 |
| memfrob | glibc 把字节串 XOR 0x2a 的“加密”函数 |

---

## 8. maze7：伪造 ELF 头制造溢出

**漏洞**：程序解析 ELF 的 section 头，循环 `read(fd, stackbuf, e_shentsize)`——`e_shentsize` 来自文件，可控的读长度 → 栈溢出。

**利用**：伪造 ELF：`e_shoff=0x40`、`e_shentsize=0x200`、`e_shnum=1`。在偏移 0x40 与 0x240 放两份 payload（read 两次）；payload 在偏移 0x40 处覆盖返回地址。ASLR 关闭、栈可执行，gdb 量出 `buf=0xffffdd84`，直接 ret 到栈 shellcode。

| 生僻词 | 含义 |
|---|---|
| e_shoff / e_shentsize | ELF section 头表的偏移 / 每项大小 |
| ASLR | 地址空间布局随机化（这关是关的） |
| saved EIP | 栈上保存的返回地址 |

---

## 9. maze8：格式串改 strlen@GOT

**漏洞**：密码错误分支 `snprintf(outbuf, 0x200, buf)`——输入被当成**格式串**。

**利用**：
1. buf 前部放命令：`cat /etc/maze_pass/maze9 > /tmp/mz8_out; chmod 644 /tmp/mz8_out #`；
2. 指针表放偏移 0x100，从第 198 个参数（`%198$`）开始引用；
3. 用 `%…c` 控制已输出字符数，4 次 `%hhn`（按字节写）把 `strlen@GOT (0x804b288)` 写成 `system (0xf7dc0ce0)`（ASLR=0）；
4. 随后 `strlen(outbuf)` 变成 `system(outbuf)`，命令执行，从 `/tmp/mz8_out` 读出最终密码。

| 生僻词 | 含义 |
|---|---|
| 格式串 | printf 系函数把用户输入当 format 导致的漏洞 |
| %hhn | 按 1 字节写入已输出字符数 |
| snprintf | 有长度上限的格式化输出（这里被滥用） |

---

## 10. 通关心得

1. **Maze 是 setuid 系列教材**：每关一个独立漏洞面（竞争/链接/栈/格式串），但都围绕「如何让 euid=mazeN 的进程吐出 `/etc/maze_pass/mazeN+1`」。
2. **环境特征要先摸清**：这组关卡 ASLR=0、libc 固定、32 位 non-PIE——地址全部可以 gdb 量死，难度骤降。
3. **交互坑多于漏洞坑**：stdio 预读、ptrace 反调试、输出拼接，都得在 exp 里显式处理，否则“漏洞打中了却拿不到密码”。
4. **密码只存哈希**：仓库里写 SHA-256，明文放本地 gitignore，避免一锅端泄露全系列通行证。
