# Git 日常工作流速查

> 面向“现在就要操作”的场景。这里给最短路径和命令前后效果；完整规则、异常边界和危险操作见 [Handbook](02-Git协作与工程规范Handbook.md)。

## 0. 每次开始前：三分钟检查

```bash
git status --short
git branch --show-current
git remote -v
```

如果看到不属于本次任务的修改、未跟踪文件、秘密、日志或构建产物，先停止并确认。不要为了开始工作自动执行 `stash`、`reset`、`clean` 或删除文件。

## 1. 首次接入：环境初始化

新电脑、新账号第一次操作 Git 时，先完成一次性环境准备，已完成可跳过。

### 检查 Git 是否安装

```bash
git --version
```

未安装：Windows 用 `winget install Git.Git` 或到 git-scm.com 下载；Ubuntu/Linux 用 `sudo apt install git`。

### 配置个人身份（每个账号一次）

```bash
git config --global user.name "Zhang San"
git config --global user.email "zhangsan@example.com"
git config --global init.defaultBranch main
```

Commit 作者信息使用你自己的姓名和邮箱，不要让整个团队共用一个身份；某个仓库需要不同身份时，进入该仓库去掉 `--global` 再设置。

### 选择连接方式：SSH 或 HTTPS

| 方式 | Remote 示例 | 适用 |
|---|---|---|
| SSH | `git@github.com:ORG/REPO.git` | 长期开发默认，配置一次后免密 |
| HTTPS | `https://github.com/ORG/REPO.git` | 临时环境，或网络策略只允许 HTTPS |

GitHub 不接受“账号+密码”作为 Git 密码；HTTPS 通过凭据管理器、浏览器登录或 Personal Access Token 完成认证。

### 生成并添加 SSH 密钥

Windows PowerShell 与 Ubuntu/Linux 都可使用：

```bash
ssh-keygen -t ed25519 -C "zhangsan@example.com"
```

接受默认路径并设置口令。私钥 `~/.ssh/id_ed25519` 不要发给任何人，只把公钥上传：

```bash
# Windows PowerShell
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub
# Ubuntu/Linux
cat ~/.ssh/id_ed25519.pub
```

把公钥内容粘贴到 GitHub → Settings → SSH and GPG keys → New SSH key，然后测试：

```bash
ssh -T git@github.com
```

首次连接要求确认 GitHub 主机指纹，应与 GitHub 官方公布的指纹核对后再接受。

### 验证

```bash
git config user.name
git config user.email
git clone git@github.com:ORG/REPO.git
```

## 2. 从 GitHub 下载项目

### GitHub 已有仓库，本地没有代码

```bash
git clone git@github.com:ORG/REPO.git
cd REPO
```

执行前：本地没有项目目录；执行后：得到完整历史、默认分支和名为 `origin` 的远端，但不会替你创建开发分支。

### 本地已有普通文件夹，要上传到空 GitHub 仓库

先确认目标仓库确实是空的，再在本地项目目录执行：

```bash
git init -b main
git status --short
# 只添加确认过的源码、测试、配置和文档，不要机械 git add .
git add -- .gitignore README.md src tests
git diff --cached
git commit -m "chore(repo): 初始化项目仓库"
git remote add origin git@github.com:ORG/REPO.git
git push -u origin main
```

若本地和 GitHub 都已经有独立历史，先停止日常上传流程，不能因为 Push 被拒绝就直接 Force Push 或使用 `--allow-unrelated-histories`。

### 已有本地 Git 仓库，只是还没有远端

```bash
git remote -v
git remote add origin git@github.com:ORG/REPO.git
git push -u origin main
```

如果提示 `remote origin already exists`，使用 `git remote -v` 检查；地址要更换时用：

```bash
git remote set-url origin git@github.com:ORG/NEW-REPO.git
```

## 3. 从最新 `develop` 开始一个任务

多人、长期维护、部署或软硬件项目通常使用 `main + develop`。小工具可能只有 `main`；不要擅自创建 `develop`。

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feat/<short-topic>
```

分支前缀建议：`feat/` 新功能、`fix/` 修复、`refactor/` 重构、`test/` 测试、`docs/` 文档、`chore/` 维护、`hotfix/` 稳定版紧急修复。

## 4. `branch`、`switch` 和 `switch -c` 的区别

| 命令 | 创建？ | 切换？ | 结果 |
|---|---:|---:|---|
| `git branch` | 否 | 否 | 列出分支 |
| `git branch feat/demo` | 是 | 否 | 创建后仍在原分支，Commit 仍会进入原分支 |
| `git switch feat/demo` | 否 | 是 | 切到已有分支 |
| `git switch -c feat/demo` | 是 | 是 | 创建并立即切换，日常最常用 |
| `git checkout -b feat/demo` | 是 | 是 | 旧式写法；新文档优先使用 `switch -c` |

## 5. 修改、暂存和 Commit

```bash
git status
git diff

# 精确暂存本次任务的文件或代码块
git add -- src/module.py tests/test_module.py docs/usage.md
git diff --cached
git diff --check

git commit -m "fix(module): 修复超时后资源未释放"
```

Commit 格式：`<type>(<scope>): <中文简述>`。一个 Commit 对应一个可以独立说明、审核、验证和回退的逻辑目的；实现、不可分割的测试、配置和文档可以在一起，不按文件数量机械拆分。

## 6. 推送个人分支和创建 PR

远端写操作需要明确授权。获得授权后：

```bash
git push -u origin feat/<short-topic>
```

然后在 GitHub 创建 Pull Request（PR，请求把分支合入共享分支），填写背景、修改、未修改内容、风险、验证、文档和回滚方式。普通开发分支默认使用 **Squash and merge（压缩合并）** 合入 `develop`：一个 PR 的多个过程性 Commit 在 `develop` 中成为一个清晰 Commit。

## 7. 更新本地分支：`fetch`、`pull` 和 `--ff-only`

```bash
git fetch origin
```

只更新本地保存的 `origin/<branch>` 远端引用，当前分支和文件不变。

```bash
git pull
```

先 Fetch，再按本机/仓库配置 Merge（合并）或 Rebase（变基）到当前分支；分叉时行为可能因配置不同而不同。

```bash
git pull --ff-only origin develop
```

只允许 Fast-forward（快进）：本地只是落后就把指针向前移动；本地和远端分叉就停止，不自动创建 Merge Commit，也不重放本地 Commit。共享主线更新优先使用它。

执行前后示例：

```text
本地 A─B，远端 A─B─C  → pull --ff-only → 本地和远端都到 C
本地 A─B─E，远端 A─B─C → 命令停止，先判断 E 应该如何处理
```

## 8. 本地合并另一个分支

```bash
git switch develop
git pull --ff-only origin develop
git merge --no-ff feat/<short-topic>
```

`merge` 会把两个历史合到当前分支；执行前确认当前分支是“接收修改”的分支。团队通过 GitHub PR 时，优先使用页面上的 Squash and merge，而不是在共享分支直接合并。

## 9. 解决冲突

```bash
git status
# 打开冲突文件，处理 <<<<<<<、=======、>>>>>>> 标记
git add -- <已解决文件>
git diff --cached
git commit   # 如果是 merge，完成合并提交
```

如果还没准备好：

```bash
git merge --abort
```

它只取消当前这次 Merge；不要用 `reset --hard` 代替。若冲突发生在 Rebase：

```bash
git rebase --continue
git rebase --abort
```

不确定哪一方应保留时停止并询问，不能盲目选 `ours` 或 `theirs`。

## 10. 本地取消或恢复修改（高风险）

| 目标 | 命令 | 说明 |
|---|---|---|
| 取消未暂存的单个文件修改 | `git restore -- <file>` | 会丢弃该文件工作区修改，先确认目标 |
| 取消已暂存但未提交的文件 | `git restore --staged -- <file>` | 只撤出暂存区，不丢工作区内容 |
| 取消一次未完成 Merge | `git merge --abort` | 优先于手工 Reset |
| 查看丢失的提交指针 | `git reflog` | 只读查看 HEAD 曾经指向哪里 |
| 让当前分支回到某个提交但保留改动 | `git reset --soft <sha>` | 提交被撤销，改动仍在暂存区 |
| 让当前分支回到某个提交并取消暂存 | `git reset --mixed <sha>` | 默认模式，改动留在工作区 |
| 回到某个提交并丢弃之后的改动 | `git reset --hard <sha>` | 破坏性操作，必须逐次确认并核对 SHA |

`reset --hard`、`clean -fd`、Force Push 和删除分支都不是普通“整理工作区”命令。

## 11. 日常完成检查

```bash
git diff --check
git status
git diff HEAD --stat
git log --oneline --decorate -n 5
```

确认没有秘密、日志、缓存、构建产物、大文件和无关修改；报告实际运行过的检查，不要把“应该通过”写成“已通过”。

## 12. 记录文件的快速判断

- Commit：写代码具体改变了什么。
- PR：写这批修改为什么合入、怎样验证、有什么风险。
- CHANGELOG：只在确定发布版本时，写使用者能感知的变化；不设 `[Unreleased]`。
- ADR：写长期技术选择为什么这样做。
- Development Log：写复杂调试的现象、证据、根因、失败方案和遗留问题。

深入内容：

- [Commit 与提交信息](专题参考/02-Commit与提交信息.md)
- [分支、PR 与 Squash 合并](专题参考/03-分支、PR与Squash合并.md)
- [同步、合并与冲突](专题参考/04-同步、合并与冲突.md)
- [版本、Tag、Release 与 CHANGELOG](专题参考/05-版本、Tag、Release与CHANGELOG.md)
- [ADR 与 Development Log](专题参考/06-ADR与Development%20Log.md)
