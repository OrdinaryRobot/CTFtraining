# Skills 目录（单一主 Skill）

本目录只维护**一个**网络安全主 skill —— [`cybersecurity/`](cybersecurity/SKILL.md)。知识按知识域拆分在 `references/`，不再按网站/单题拆成多个 skill。

```text
skill/
├── README.md                 # 本索引
└── cybersecurity/
    ├── SKILL.md              # 主入口：触发条件 / 知识地图 / 通用方法论 / reference 路由
    ├── references/
    │   ├── ai-security.md    # AI 安全 / prompt injection / 工具调用型注入（实测最丰富）
    │   ├── crypto.md         # 密码学：ZipCrypto 已知明文 + bkcrack + CRC 门禁；其余 TODO
    │   ├── misc.md           # 流量取证 / Lightsocks 替换表 / 压缩包取证；其余 TODO
    │   ├── web.md            # TODO（尚无实测沉淀）
    │   ├── pwn.md            # TODO（尚无实测沉淀）
    │   ├── reverse.md        # TODO（尚无实测沉淀）
    │   └── workflow.md       # 选题 / 记录 / 闭卷分账 / 远程 lab / 团队 hub 同步
    └── scripts/
        ├── log_tool_call.py
        ├── probe_targets.ps1
        ├── remote_lab.py
        └── sync_skills.py
```

## 历史迁移说明（2026-12-21）

原来按主题/流程拆分的 8 个 skill（4 个 AI-security/harness 知识 skill + `ctf-practice` / `ctf-target-finder` / `remote-lab` / `team-sync`）以及本 README 中的两轮实测总结，已去重归并到 `cybersecurity/` 的 `SKILL.md` 与 `references/`：

- AI 安全战法、诊断表、各轮关卡结果 → `cybersecurity/references/ai-security.md`
- ZipCrypto/known-plaintext/CRC 门禁 → `cybersecurity/references/crypto.md`
- 流量/替换表/压缩包取证 → `cybersecurity/references/misc.md`
- 选题、会话记录、Fast Mode、闭卷/辅助分账、三振停手、环境 workaround、Lakera 客户端、远程 SSH lab、团队同步 → `cybersecurity/references/workflow.md`
- 原始 session/经验/技巧/失败证据仍保留在 `memory/training/` 与 `experience/training/`，未删除。

## 团队共享同步

```powershell
python skill\cybersecurity\scripts\sync_skills.py status
python skill\cybersecurity\scripts\sync_skills.py pull
python skill\cybersecurity\scripts\sync_skills.py push -m "docs(skill): ..."
```

服务器共享 hub（裸仓库 + post-receive 实时镜像）与协作者工作流见 `cybersecurity/references/workflow.md` §7。服务器端旧结构待用户确认后再同步更新。
