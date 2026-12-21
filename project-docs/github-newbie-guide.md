# GitHub 仓库萌新使用指南

面向刚开始使用 GitHub、对仓库操作不太熟悉的新手。

> 本文由原根目录 `GitHub仓库萌新使用指南.docx`（Word 文档）转为 Markdown，便于版本管理与差异对比；正文内容保持不变。

## 开始前：本指南的保守假设

因为你没指定具体平台界面和仓库类型，我先说明本指南基于以下假设，若与你实际情况不符，以你看到的界面为准：

| 项目 | 本指南假设 |
|---|---|
| 平台 | GitHub 网页版 + GitHub Desktop 桌面客户端（Windows） |
| 仓库类型 | 普通公开仓库（Public），个人先上手，之后再加协作者 |
| 操作范围 | 从零建库 → 拉到本地 → 改文件 → 提交 → 推送 → 拉更新 → 与人协作 |
| 界面位置 | 按钮位置可能随 GitHub 版本变化，找相近名称即可 |

## 第一部分：先认识几个词（后面反复用到）

| 术语 | 一句话解释 |
|---|---|
| 仓库 Repository | 存项目文件的"云端文件夹"，带历史记录 |
| Clone 克隆 | 把云端仓库下载一份到本机 |
| Commit 提交 | 把本机的改动打成一个"存档点" |
| Push 推送 | 把本地存档点上传到 GitHub |
| Pull 拉取 | 把 GitHub 上的新改动下载到本机 |
| 分支 Branch | 平行的时间线，默认分支叫 main |
| README | 仓库首页展示的说明文档（.md 文件） |
| License | 授权协议，别人能不能/怎么用你的代码 |
| .gitignore | 忽略清单，列在这里的文件不会被上传 |

## 第二部分：从零建库并传上去（照着做）

### 步骤 1：注册并登录 GitHub

- 打开 github.com → Sign up（已有账号直接 Sign in）
- 完成标志：右上角显示你的头像

### 步骤 2：创建新仓库

- 点右上角 + → New repository，依次填写：
  - · Repository name：英文/数字/连字符，如 my-first-repo
  - · Description：一句话描述（可跳过）
  - · 选 Public（别人能看到）或 Private（仅自己）
  - · 勾选 Add a README file（萌新友好，先有个首页）
  - · Add a license：选 MIT License
- 点 Create repository
- 完成标志：仓库里能看到 README.md 和 LICENSE 两个文件

### 步骤 3：把仓库克隆到本地

- 在仓库页面点绿色按钮 `<> Code` → Open with GitHub Desktop
- Desktop 弹出后，选本地存放路径（如 `D:\Github`）→ 点 Clone
- 完成标志：本地多了个同名文件夹，里面有 README.md（.git 是隐藏目录，看不到是正常的）

### 步骤 4：在本地改文件

- 用记事本或 VS Code 打开 README.md，随便改点内容并保存；也可以新建文件放进去
- 完成标志：文件已保存

### 步骤 5：提交（Commit）

- 打开 GitHub Desktop，左侧 Changes 标签会显示你改了哪些文件
- 左下角 Summary 栏填一句说明，如"更新README"（必填，不填会报错）
- 点 Commit N files to main
- 完成标志：Changes 列表清空，History 里多了一条记录

### 步骤 6：推送（Push）

- 点右上角 Push origin
- 去 GitHub 网页刷新仓库页面
- 完成标志：网页上能看到你刚改的内容

## 第三部分：日常循环（记住这四个字）

以后每天用仓库，就是重复这个循环：

| 动作 | 怎么做 | 目的 |
|---|---|---|
| 改 | 在本地编辑文件 | 干活 |
| 存 | Desktop 里 Commit（填 Summary） | 打存档点 |
| 传 | Push origin | 同步到云端 |
| 拉 | Pull origin | 拿到别人/另一台电脑的更新 |

**铁律：改完先 Commit 再 Push；每次开始干活前先 Pull，避免冲突。**

## 第四部分：和别人一起用

| 想做什么 | 怎么做 |
|---|---|
| 让别人能直接改 | Settings → Collaborators → Add people，输入对方 GitHub 用户名 |
| 拉取别人的更新 | Desktop 顶部 Fetch origin，然后 Pull origin |
| 外人贡献代码 | 对方 Fork 仓库 → 改完提 Pull Request → 你在仓库 Pull requests 里审核合并 |

## 第五部分：常见检查点（卡住时对照）

| 现象 | 检查 |
|---|---|
| Commit 按钮灰的/报错 | Summary 空着？填上再点 |
| 网页看不到我的改动 | 只 Commit 没 Push？点 Push origin |
| Push 要登录/报错 | 确认 GitHub Desktop 已登录账号 |
| 出现冲突（Conflict） | 先 Pull，按提示解决冲突文件后再 Commit |
| 不想传某个文件 | 把文件名写进 .gitignore |

## 第六部分：踩坑提醒

- · 别把密码、Token、密钥文件上传——公开仓库谁都能看
- · 大文件/原始数据写进 .gitignore（如 `memory/data/raw/`），别传云端
- · 网络问题：国内 GitHub 常连不上，需要代理；连不上时先检查代理工具是否开着
