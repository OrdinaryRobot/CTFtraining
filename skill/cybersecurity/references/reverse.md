# Reverse（TODO）

> 状态：**TODO — 本工作区尚无 Reverse 方向的实测训练沉淀；不编造战法与答案。**

- 目标平台（来自 README 训练清单，仅作选题参考）：pwn.college（长线）、看雪/吾爱破解（资料参考）。
- 工作区已安装工具（jadx / apktool / capstone / keystone / unicorn / pefile 等）见 `experience/docs/TOOLS.md` 与 `tooling/tools/`；静态分析前先按安全规范隔离不可信附件。
- 首次刷题前按 `references/workflow.md` 选题/建 session；解题后用实测证据补全本文件。

## TODO 子主题

- [x] 静态分析 / 反编译（ELF，2026-12-22 远程 lab `overthewire-maze` 静态分析）
- [ ] 动态调试 / 脱壳 / 反调试
- [ ] 算法还原与约束求解
- [ ] 虚拟机 / 字节码逆向
- [ ] 移动端逆向

## 实测沉淀：overthewire-maze 32-bit ELF 静态分析

> 证据：远程授权 lab `~/ctf-lab/challenges/overthewire-maze/`（maze0–maze6，32-bit，带 `-g` 且多数 not stripped）。服务器缺 32-bit 动态 loader，故采用静态分析 + `qemu-i386`（仅静态 `maze3` 可直接运行）。

### 工具与判断顺序

1. `file` + `readelf -l` 看 ELF 类型、是否 stripped、`GNU_STACK` 是否 RWE。
2. `nm -C`（若有符号）定位 `main`/关键函数。
3. `objdump -d -M intel` 读逻辑；`objdump -s -j .rodata` 读常量字符串。
4. 静态二进制用 `qemu-i386 ./maze3` 直接验证输出。

### 已静态解出的层级

| 层级 | 类型 | 结论 / 证据 |
|---|---|---|
| maze1 | 打印 | `puts("Hello World!")`；输出即 `Hello World!` |
| maze3 | 静态 asm | `qemu-i386 ./maze3` 输出 `./level4 ev0lcmds!` |
| maze5 | username/key | 本地 `foo(u,k)`：`s="printlol"`，对 i=0..7 做 `s[i]=s[i]-2*i-(u[i]-'A')`，再与 `k[i]` 逐字节比较。取 `u="AAAAAAAA"` 得 `k="ppehlbc^"`（Python 复现 `s_final==key`） |
| maze6 | memfrob | `fopen(argv[1],"a")` + `strcpy(argv[2])` + `memfrob(buf,strlen)`，再 `fprintf("%s : %s", argv[1], buf)`；即 XOR 42 后追加写入文件 |

### 未完全打通（记录边界）

- **maze0**：`access("/tmp/128ecf542a35ac5270a87dc740918404")` 后读取并打印；该 flag 文件在服务器不存在，无法直接得到内容。
- **maze2**：`strncpy(argv[1], 8)` 后 `call buf`，`GNU_STACK` 为 RWE（可执行栈）。8 字节不足以放完整 shellcode；思路是放 shellcode 到环境变量（EGG）并用 8 字节 `mov eax,<addr>; jmp eax`（或类似）跳过去。需 32-bit 运行时或已知栈地址验证。
- **maze4**：ELF 头 + program header 校验（`e_ident[7]*e_ident[8] == p_paddr` 且文件大小 <= 0x7b）后 `execv` 该文件；属于“构造一个通过校验的小 ELF 再执行”的题型，尚未构造出通过样例。

### 复用注意

- 这些是 32-bit 编译、带调试信息；别把“有符号名”当成常态，先养成 `readelf -l`/`objdump -d` 的无符号路径。
- 缺 32-bit loader 时优先 `qemu-i386` 跑静态二进制；动态二进制改静态分析或准备完整 32-bit 环境。

