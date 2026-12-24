# CTFHub 工具目录速查（2026-12-24 快照）

> 来源：<https://www.ctfhub.com/#/tools>  
> 获取日期：2026-12-24。本站工具页当时共 **95** 条工具体，热门标签 10 类：Web、Misc、暴力破解、SQL注入、抓包、隐写、Reverse、Pwn、RSA、版本控制(VCS)。  
> 获取方式：工具页前端调用 CTFHub 的公开目录接口 `https://api.ctfhub.com/User_API/Tools/getAll` 与 `getHotCategory`；本文件是对目录标题/标签的索引与人工筛选，**没有下载或执行其中工具**。页面是“目录 + 官网/下载链接”，不是在线运行器。  
> 注意：目录中不少条目是 Windows 商业软件、旧项目或第三方下载包；使用前优先去官方 GitHub/官网核对来源、许可证与哈希，只在公开/授权靶场使用。

## 一句话结论

CTFHub 工具页主要是**传统 CTF 工具目录**，95 条中没有看到 AI 安全 / Prompt Injection / Agent 类工具。对你现在“AI 安全主攻、Crypto/Misc 次主攻、Web 有空再刷”的路线，它更适合补充 **Crypto、Misc、Web 的基础工具**，Pwn/逆向只作长线参考。

## 优先值得看的

### 密码学 / Misc（次主攻）

| 工具 | 用途 |
|---|---|
| [SageMathCell](https://sagecell.sagemath.org/) | 在线 SageMath，做密码学/代数计算；本地 SageMath 暂未安装 |
| [CRC32-Tools](https://github.com/AabyssZG/CRC32-Tools) | ZIP CRC32 碰撞/还原，和 `The truth of Plain` 一类压缩包题相关 |
| [RSA Wiener Attack](https://github.com/pablocelayes/rsa-wiener-attack) | RSA 小私钥指数攻击 |
| [factordb](http://factordb.com/) · [yafu](https://sites.google.com/site/bbuhrow/) | 大整数分解、RSA 辅助 |
| [binwalk](https://github.com/ReFirmLabs/binwalk) | 从固件/镜像中提取隐藏文件和代码 |
| [StegOnline](http://stegonline.georgeom.net) · [pngcheck](http://www.libpng.org/pub/png/apps/pngcheck.html) | 图片隐写查看、PNG 结构检查 |
| [CyberChef](https://github.com/gchq/CyberChef) | 编解码、加解密、压缩包、隐写等一站式工具；本地已有离线版 |
| [dcode](https://www.dcode.fr/) · [quipqiup](https://www.quipqiup.com/) | 古典密码/编码在线辅助 |

### Web（有空再刷）

- [GitHack](https://github.com/BugScanTeam/GitHack) — `.git` 泄漏还原源码
- [dvcs-ripper](https://github.com/kost/dvcs-ripper) — 版本控制/备份文件泄漏类利用
- [HashPump](https://github.com/bwall/HashPump) — 哈希长度扩展攻击
- [php_mt_seed](https://www.openwall.com/php_mt_seed/) — PHP `mt_rand()` 种子爆破
- [Flask Session Cookie Decoder/Encoder](https://noraj.github.io/flask-session-cookie-manager/) — Flask session cookie 解析
- [c-jwt-cracker](https://github.com/brendan-rius/c-jwt-cracker) — JWT 密钥爆破
- 现有已覆盖：`sqlmap`、`dirsearch`、Burp Suite

### 长线：逆向 / Pwn / 取证

- 逆向：[Ghidra](https://ghidra-sre.org/)、[Detect It Easy](https://github.com/horsicq/Detect-It-Easy)、[jd-gui](https://java-decompiler.github.io/)、[dnSpy](https://github.com/0xd4d/dnSpy/)、[Bytecode Viewer](https://bytecodeviewer.com/)
- Pwn：[checksec](https://github.com/slimm609/checksec.sh)（`.venv` 里已有 `checksec.exe`）、[libc-database](https://github.com/niklasb/libc-database)、[libc.blukat.me](https://libc.blukat.me/)、[gdb-peda](https://github.com/longld/peda)
- 取证：[volatility](https://www.volatilityfoundation.org/)、[MemProcFSHunter](https://github.com/memprocfshunt/MemProcFSHunter)

> 当前 Windows 环境没有 WSL/GDB，`gdb-peda`、`libc-database` 等 Linux 向工具暂时不便直接用；Pwn/逆向先作长线了解。

## 不用重复装的（仓库已有）

`sqlmap`、`dirsearch`、Burp Suite、Wireshark、CyberChef、Stegsolve、010 Editor、IDA Pro、ExeInfoPE、jadx、apktool、pwntools、checksec（`.venv` 里已有）、gmpy2 等。CTFHub 页面出现同名条目时不必重复下载。

## 现在最值得补的 5 个

1. **SageMathCell**（在线先用，替代暂时没有的 SageMath）
2. **CRC32-Tools**（ZIP / CRC 类 Misc）
3. **GitHack**（Web 源码泄漏）
4. **HashPump**（Web 哈希长度扩展）
5. **binwalk**（Misc 二进制/固件提取）

---

## 附录：全量目录索引（95 条，仅标题与标签）

> 由目录接口返回的标题和标签生成，未逐项验证当前可下载性；按原返回顺序排列。第 95 条 `egg` 是页面彩蛋，不是实用工具。

| # | 工具 | 标签 |
|---:|---|---|
| 1 | [随波逐流]CTF编码工具 | Crypto, Misc |
| 2 | Poseidon | 区块链(BlockChain), Misc |
| 3 | MemProcFSHunter | 取证(Forensics), Misc |
| 4 | R-Studio | 取证(Forensics), Misc |
| 5 | Enyo | macOS, Linux, Windows, 版本控制(VCS), Web |
| 6 | CRC32-Tools | 压缩包, Misc |
| 7 | ExeInfoPE | macOS, Linux, Windows, Reverse |
| 8 | Detect it Easy(DiE) | macOS, Linux, Windows, Reverse |
| 9 | Bytecode Viewer | Java, Android, Reverse, Misc |
| 10 | SageMathCell | Website, Crypto |
| 11 | SageMath | Crypto |
| 12 | StegOnline | 图片, Website, 隐写, Misc |
| 13 | cRARk | 压缩包, Linux, Windows, 暴力破解, Misc |
| 14 | brainfuck | Website, Crypto |
| 15 | jsfuck | Website, Crypto |
| 16 | MATLAB | Crypto |
| 17 | wolfram | Website, Crypto |
| 18 | dcode | Website, Crypto |
| 19 | quipqiup | Website, Crypto |
| 20 | Android Backup Extractor(abe.jar) | Android, Misc |
| 21 | Forensic ToolKit(FTK) | 取证(Forensics), Misc |
| 22 | Autopsy | 取证(Forensics), Misc |
| 23 | gmpy2 | Crypto |
| 24 | Python-dsstore | 版本控制(VCS), Web |
| 25 | dvcs-ripper | 版本控制(VCS), Web |
| 26 | CyberChef | Website, Crypto, Misc |
| 27 | WinHex | 取证(Forensics), Windows, 隐写, Misc |
| 28 | OllyDBG | Windows, Reverse |
| 29 | 超级字典生成器 | PenTest, Windows, 暴力破解, Misc, Web |
| 30 | RAR Password Unlocker | 压缩包, Windows, 暴力破解, Misc |
| 31 | nps | 代理, PenTest, Linux, Windows, Web |
| 32 | RSA Wiener Attack | Script, Crypto, RSA |
| 33 | 手机按键音识别(Detect DTMF Tones) | Website, Misc |
| 34 | masscan | 端口扫描, macOS, Linux, Windows, Web |
| 35 | HxD | Windows, Misc |
| 36 | DirBuster | PenTest, 暴力破解, Web |
| 37 | nmap | 端口扫描, PenTest, macOS, Linux, Web |
| 38 | Fiddler | 代理, Windows, Web |
| 39 | Seay SVN漏洞利用工具 | Windows, 版本控制(VCS), Web |
| 40 | Proxifier | iOS, 代理, Misc, Web |
| 41 | Ghidra | 调试, Reverse |
| 42 | JEB | Android, Reverse |
| 43 | jadx-gui | Java, Android, Reverse |
| 44 | Wireshark | 流量分析, Misc |
| 45 | PsQREdit | 图片, Misc |
| 46 | RSATools | Crypto, RSA |
| 47 | GitHack | 版本控制(VCS), Web |
| 48 | Parallels Desktop | 虚拟机, Pwn, Web |
| 49 | VirtualBox | 虚拟机, Pwn, Web |
| 50 | VMware Workstation | 虚拟机, Pwn, Web |
| 51 | volatility | 取证(Forensics), Misc |
| 52 | ELF Parser | Pwn |
| 53 | checksec | Pwn |
| 54 | dirsearch | Web |
| 55 | jd-gui | Java, Reverse, Web |
| 56 | Apktool | Mobile, Android, Reverse |
| 57 | libc database search | Libc, Pwn |
| 58 | libc-database | Libc, Pwn |
| 59 | HashPump | Web |
| 60 | binwalk | 隐写, Misc |
| 61 | gdb-peda | 插件, 调试, Pwn |
| 62 | PwnTools | Pwn |
| 63 | uncompyle6 | Reverse, Web |
| 64 | unpy2exe | Reverse |
| 65 | dnSpy | 调试, Reverse |
| 66 | 飘云阁密码学综合工具 | Crypto |
| 67 | Elcomsoft Forensic Disk Decryptor(EFDD) | Misc |
| 68 | Detect DTMF Tones | Audio, Misc |
| 69 | php_mt_seed | Web |
| 70 | stegdetect | 图片, 隐写, Misc |
| 71 | 010 Editor | 取证(Forensics), 隐写, Misc |
| 72 | Elcomsoft Wireless Security Auditor | 抓包, 暴力破解, Misc |
| 73 | OutGuess | 图片, 隐写, Misc |
| 74 | hashcat | 暴力破解, Misc |
| 75 | Advanced Office Password Recovery | Office, 暴力破解, Misc |
| 76 | Advanced Archive Password Recovery | 压缩包, 暴力破解, Misc |
| 77 | Alternate Stream View | 隐写, Misc |
| 78 | Adobe PhotoShop | 图片, 隐写 |
| 79 | Adobe Audition | 隐写, Misc |
| 80 | ezgif | 图片, 隐写, Misc |
| 81 | pngcheck | 图片, 隐写, Misc |
| 82 | factordb | Crypto, RSA |
| 83 | yafu | Crypto, RSA |
| 84 | thc-hydra | 暴力破解, Misc, Web |
| 85 | Flask Session Cookie Decoder/Encoder | Web |
| 86 | ZipCenOp | 压缩包, Misc |
| 87 | c-jwt-cracker | 暴力破解, Misc, Web |
| 88 | AntSword | Web |
| 89 | Ziperello | 压缩包, 暴力破解, Misc |
| 90 | IDA Pro | 调试, Reverse |
| 91 | Audacity | Audio, 隐写, Misc |
| 92 | Stegsolve | 图片, 隐写, Misc |
| 93 | sqlmap | SQL注入, Web |
| 94 | BurpSuite | Web |
| 95 | egg |  |
