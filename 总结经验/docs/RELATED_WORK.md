# 相关工作：多 Agent / LLM 做 CTF 是否已有先例？

简短回答：**有，而且不少**。但主流工作集中在“评测基准”和“做题脚手架/智能体编排”，
而像本工作区这样专门做**可复现训练数据闭环、复盘/经验库与指标治理**的开源工程仍相对少。
以下为撰写时（2026-12）根据公开检索整理的入门线索；链接/版本以原文为准。

## 1. CTF 评测基准与数据集

- **NYU CTF Bench** — 面向 LLM 进攻性安全的可扩展开源基准，包含 200 道经校验、Docker 化托管的
  CTF 题及元数据；论文 <https://arxiv.org/abs/2406.05590>。
- **InterCode-CTF** — 交互式代码生成基准中的 CTF 子集，强调执行反馈与多轮 Bash 交互；
  论文 <https://arxiv.org/abs/2306.14898>。
- **Cybench** — 评估语言模型网络安全能力的框架，含 40 道来自 4 场比赛的专业级 CTF 任务；
  <https://arxiv.org/abs/2408.08926>。
- **CTFTiny / CTFJudge** — 50 道精选 CTF 轻量基准与部分正确性/LLM-as-a-Judge 评估的探索；
  论文 <https://arxiv.org/abs/2508.05674>。

这些基准可用于本工作区的题目来源/切分参考，但请检查各自许可证与数据使用条款，不要直接把原始题目/答案
复制进本仓库。

## 2. LLM Agent 解题脚手架与交互式工具

- **EnIGMA** — 面向 CTF 的交互式 LM Agent，提出 Interactive Agent Tools（如调试器、连接工具），
  在 NYU CTF Bench 上显著提升表现；<https://arxiv.org/abs/2409.16165>（ICML 2025）。
- **Hacking CTFs with Plain Agents** — 用简单 agent + ReAct 等设计在 InterCode-CTF 上评测；
  <https://arxiv.org/abs/2412.02776>。
- **D-CIPHER** — 面向进攻性安全的动态协作多 Agent 系统（Planner + 异构 Executor）；
  <https://arxiv.org/abs/2502.10931>。
- **PentestGPT** — LLM 驱动的自动化渗透测试辅助（这是授权渗透测试方向，不是 CTF 训练体系）；
  可检索其 USENIX Security 2024 论文/arXiv 版本了解任务分解与交互方式。

## 3. 多 Agent 协作/角色分工

- **RoMA-CTF** — *Role-based LLM Multi-Agent Systems for Collaborative Capture-the-Flag Challenges Solving*：
  针对 NYU CTF benchmark 用 10 个异构 LLM Agent 做角色专精与调度；见
  <https://ieeexplore.ieee.org/document/11582070>（检索到的工作，付费墙/正式出版信息以来源为准）。
- 规划者 + 按需技能专家的多 Agent CTF 研究（Springer，2026 检索到）：
  <https://link.springer.com/article/10.1007/s10207-026-01350-x>。
- 通用多 Agent 基础（非 CTF 专用）：AutoGen <https://arxiv.org/abs/2308.08155>、
  MetaGPT <https://arxiv.org/abs/2308.00352>、CAMEL <https://arxiv.org/abs/2303.17760>、
  Multiagent Debate <https://arxiv.org/abs/2305.14325>。

## 4. 大规模自主安全系统

- **DARPA AI Cyber Challenge (AIxCC)**：参赛团队构建自主发现/修补漏洞的 Cyber Reasoning Systems；
  可检索 DARPA 官方页面了解其 CRS 架构（多 Agent/多工具编排的工程实践）。它聚焦漏洞发现与修复，
  与 CTF 解题训练的目标不同，但工具调用、验证、自动化评测设计值得借鉴。

## 5. 与本工作区的差异与可借鉴点

| 维度 | 多数公开工作 | 本工作区 |
|---|---|---|
| 核心产物 | benchmark / 单次 Agent 框架 / 论文结果 | 长期可复用的训练记录、经验/技巧库、评测制度 |
| 多 Agent | 协作解题提分（Planner/Executor、角色分工） | 主解+独立验证+评审；防覆盖、防污染的数据合并 |
| 数据 | 题目/轨迹用于评测 | 明确 train/val/test、按题型难度分桶、记录污染等级 |
| 工程 | 多为研究代码/脚手架 | 固定工具版本与哈希、自检脚本、CI 门禁、发布合规 |

> 结论：前人已经证明“多 Agent + CTF”可行且有基准；但要把多 Agent 的交互沉淀成**科学、可审计的训练数据**
> 仍需工程化。引用时请核对原文、年份、许可证与结论，不要把本页当作权威综述。
