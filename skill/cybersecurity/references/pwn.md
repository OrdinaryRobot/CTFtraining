# Pwn（TODO）

> 状态：**TODO — 本工作区尚无 Pwn 方向的实测训练沉淀；不编造战法与答案。**

- 目标平台（来自 README 训练清单，仅作选题参考）：pwn.college（长线）、看雪/吾爱破解（资料参考）。
- 远程 Linux 实验环境（gdb / pwntools / qemu-user 等）用法见 `references/workflow.md` 的远程 lab 部分。
- 首次刷题前按 `references/workflow.md` 选题/建 session；解题后用实测证据补全本文件。

## TODO 子主题

- [ ] 栈溢出 / 返回导向编程（ROP）
- [ ] 格式化字符串
- [ ] 堆利用（UAF / tcache / fastbin 等）
- [ ] 整数溢出 / 逻辑漏洞
- [ ] 内核 / 沙箱 / 杂项

## 实测沉淀（远程 lab，部分）：overthewire-maze 的 pwn 相关层

> 证据：`~/ctf-lab/challenges/overthewire-maze/`（32-bit，`GNU_STACK` 部分 RWE）。已把 reverse 部分记在 `reverse.md`，此处只列 pwn 相关。

- **maze2（shellcode 执行）**：`strncpy(argv[1],8)` 后 `call buf`，栈可执行（`GNU_STACK RWE`）。8 字节限制 → 经典做法是 shellcode 放环境变量，再用短跳转指令（如 `mov eax, <addr>; jmp eax`）跳过去。尚未在 32-bit 运行时验证。
- **maze4（ELF 头校验后 execv）**：读 52 字节 ELF header 与 program header，校验 `e_ident[7]*e_ident[8] == p_paddr` 且文件大小 ≤ 0x7b，通过后 `execv` 该文件。属于“构造最小合法 ELF 并执行”题型，待验证。

> 这些层需要 32-bit loader 或完整 32-bit 环境；当前服务器仅静态 `maze3` 可用 `qemu-i386` 运行。下一步补齐环境后再验证 exploit。

