---
title: Git与GitHub团队协作操作手册
date: 2026-08-31
tags:
  - Git
  - GitHub
  - Handbook
  - 团队协作
status: draft
---

# Git 与 GitHub 团队协作操作手册

> [!abstract] 这本手册解决什么问题
> 这是一份面向日常开发的通用操作手册：既可以在忘记命令时快速查阅，也可以帮助新成员理解团队为什么这样使用 Git。
>
> Git 负责本地版本历史；GitHub 负责远程托管、Pull Request、Review、分支保护和 Release。两者有关联，但不是同一个东西。

## 0. 使用说明

### 0.1 命令中的占位符

本文命令里的下列内容需要替换成真实值，不要连尖括号一起复制：

```text
<branch>       分支名，例如 feat/user-login
<sha>          Commit哈希，例如 a1b2c3d
<file>         文件路径
<repository>   仓库名
<organization> GitHub组织名或用户名
```

除非特别注明，Git 命令在 Windows PowerShell 和 Ubuntu/Linux Bash 中相同，并且都应在仓库目录内执行。

### 0.2 风险等级

| 标记 | 含义 | 操作原则 |
|---|---|---|
| 🟢 日常安全 | 通常不覆盖已有工作 | 可按场景直接使用，仍应观察输出 |
| 🟡 需要确认 | 会改变分支、暂存区或远端状态 | 执行前检查当前分支和修改 |
| 🔴 高风险 | 可能覆盖本地修改、重写历史或删除引用 | 先建立恢复点，再执行 |
| ⛔ 团队级危险 | 影响共享分支、远程仓库或所有协作者 | 必须沟通、备份并获得明确授权 |

### 0.3 任何危险操作前先做四项检查

```bash
git status
git branch --show-current
git log --oneline --decorate -n 10
git remote -v
```

如果操作可能移动分支指针，先创建保险分支：

```bash
git branch backup/before-dangerous-operation
```

保险分支只是给当前 Commit 起一个不会随当前分支移动的名字。确认无误后再按团队规则删除，不必立即清理。

> [!danger] 不要盲目复制危险命令
> `git reset --hard`、`git clean -fd`、`git push --force-with-lease`、远端分支删除和 GitHub 仓库删除都必须先确认对象、范围及恢复方式。本手册把安全做法放在前面，把强制操作放在后面。

---

# 第一部分：一页速查

## 1. Git 的三个本地状态区

```text
工作区（正在编辑的文件）
        │ git add
        ▼
暂存区（准备进入下一次Commit的内容）
        │ git commit
        ▼
本地仓库（Commit历史）
        │ git push
        ▼
远程仓库（例如GitHub上的origin）
```

反向操作不是一个统一的“撤销”按钮：

- 工作区改错了：通常看 `git restore`；
- 暂存错了：通常看 `git restore --staged`；
- 本地 Commit 错了：根据是否 Push 选择 `commit --amend` 或 `reset`；
- 已经 Push 到共享分支：通常用 `git revert` 新建反向 Commit；
- 分支指针移动错了：用 `git reflog` 找回原 Commit。

更完整的概念说明：[[(260828) Git与GitHub基础概念——分支、Tag、Release和Git Flow]]

## 2. 高频命令速查表

| 想做什么          | 命令                                           |  风险 |
| ------------- | -------------------------------------------- | --: |
| 查看当前状态        | `git status`                                 |  🟢 |
| 查看当前分支        | `git branch --show-current`                  |  🟢 |
| 查看所有本地分支      | `git branch`                                 |  🟢 |
| 查看本地和远端分支     | `git branch -a`                              |  🟢 |
| 查看 Remote     | `git remote -v`                              |  🟢 |
| 获取远端信息但不合并    | `git fetch origin`                           |  🟢 |
| 仅允许快进地更新当前分支  | `git pull --ff-only`                         |  🟡 |
| 新建并切换分支       | `git switch -c feat/example`                 |  🟢 |
| 切换已有分支        | `git switch develop`                         |  🟡 |
| 查看未暂存差异       | `git diff`                                   |  🟢 |
| 查看已暂存差异       | `git diff --cached`                          |  🟢 |
| 暂存指定文件        | `git add <file>`                             |  🟢 |
| 交互式暂存部分修改     | `git add -p`                                 |  🟢 |
| 取消暂存但保留工作区内容  | `git restore --staged <file>`                |  🟢 |
| 创建 Commit     | `git commit -m "type(scope): summary"`       |  🟢 |
| 首次推送并关联上游     | `git push -u origin <branch>`                |  🟡 |
| 后续推送          | `git push`                                   |  🟡 |
| 临时保存修改        | `git stash push -m "说明"`                     |  🟡 |
| 恢复指定 Stash    | `git stash apply "stash@{0}"`                |  🟡 |
| 查看简洁历史图       | `git log --oneline --graph --decorate --all` |  🟢 |
| 撤销已共享的 Commit | `git revert <sha>`                           |  🟡 |
| 查找丢失的 Commit  | `git reflog`                                 |  🟢 |

## 3. 我现在应该用哪个撤销命令

| 当前情况 | 推荐工具 | 是否改写历史 |
|---|---|---:|
| 文件未暂存，想丢弃该文件修改 | `git restore <file>` | 否，但未提交修改会丢失 |
| 已暂存但未 Commit，想取消暂存 | `git restore --staged <file>` | 否 |
| 最后一次 Commit 未 Push，只想补文件或改说明 | `git commit --amend` | 是，仅本地 |
| Commit 未 Push，退回但保留为已暂存 | `git reset --soft` | 是，仅本地 |
| Commit 未 Push，退回并保留在工作区 | `git reset --mixed` | 是，仅本地 |
| Commit 已 Push 到共享分支 | `git revert` | 否，增加反向 Commit |
| 错误 Reset 后找不到 Commit | `git reflog` 后创建恢复分支 | 否，先救回引用 |
| 想删除未跟踪垃圾文件 | 先 `git clean -n` 预览 | 不涉及历史，文件可能不可恢复 |

---

# 第二部分：从零建立仓库

## 4. 第一次使用 Git

### 4.1 检查版本

```bash
git --version
```

### 4.2 配置个人身份

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

检查结果：

```bash
git config --global --list
```

这些信息会写进之后创建的 Commit。不要让整个团队共用一个姓名和邮箱，也不要把 GitHub 密码写进 Git 配置。

如单个仓库必须使用不同身份，在仓库内设置，不加 `--global`：

```bash
git config user.name "Your Project Name"
git config user.email "project-email@example.com"
```

> [!rule] 本团队默认
> 每位成员使用自己的 Git 身份。Commit 的作者信息用于追踪修改和沟通，不使用公共账号伪装成同一个作者。

## 5. 选择 SSH 还是 HTTPS

| 方式 | Remote示例 | 适合情况 |
|---|---|---|
| SSH | `git@github.com:organization/repository.git` | 长期开发，配置一次后使用方便；团队默认推荐 |
| HTTPS | `https://github.com/organization/repository.git` | 临时环境，或网络策略只允许HTTPS |

GitHub 不接受账号密码作为 Git HTTPS 密码。HTTPS 通常通过凭据管理器、浏览器登录或 Personal Access Token 完成认证。

### 5.1 创建 SSH Key

Windows PowerShell 和 Ubuntu/Linux Bash 都可使用：

```bash
ssh-keygen -t ed25519 -C "your-email@example.com"
```

一般直接接受默认路径，并为私钥设置合理的口令。不要把以下私钥文件上传或发送给他人：

```text
id_ed25519
```

只把公钥内容添加到 GitHub：

```text
GitHub → Settings → SSH and GPG keys → New SSH key
```

Windows PowerShell 查看公钥：

```powershell
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub
```

Ubuntu/Linux Bash 查看公钥：

```bash
cat ~/.ssh/id_ed25519.pub
```

测试连接：

```bash
ssh -T git@github.com
```

首次连接可能要求确认 GitHub 主机指纹。应与 GitHub 官方公布的指纹核对，不要在来源不明的网络环境中直接接受。

### 5.2 把 HTTPS Remote 改成 SSH

先检查当前地址：

```bash
git remote -v
```

再修改：

```bash
git remote set-url origin git@github.com:organization/repository.git
git remote -v
```

## 6. 从 GitHub 拉取一个已有项目

### 6.1 Clone

```bash
git clone git@github.com:organization/repository.git
cd repository
git remote -v
git branch -a
```

`git clone` 会下载仓库历史、创建默认 Remote `origin`，并检出默认分支。Clone 不是 Pull：Clone 用于第一次创建本地副本，Pull 用于已有本地仓库之后的更新。

### 6.2 第一次加入团队项目后的推荐检查

```bash
git status
git remote show origin
git log --oneline --decorate -n 10
```

如果团队以 `develop` 为开发主线：

```bash
git switch develop
git pull --ff-only origin develop
```

如果本地尚无 `develop`，但远端存在 `origin/develop`：

```bash
git switch --track origin/develop
```

## 7. 本地已有代码，连接到新的 GitHub 仓库

### 7.1 远端仓库是空仓库

先在 GitHub 创建空仓库。为避免无关历史，创建时不要额外生成 README、License 或 `.gitignore`。

在本地项目目录执行：

```bash
git init
git status
git add -p
git commit -m "chore(repo): 初始化项目仓库"
git branch -M main
git remote add origin git@github.com:organization/repository.git
git remote -v
git push -u origin main
```

执行 `git add` 前先建立正确的 `.gitignore`，确认密钥、密码、日志、缓存、构建产物、数据集和大文件没有被加入。

详细边界：[[(260828) gitignore、已跟踪文件清理与Git LFS实操]]

### 7.2 远端已经有 README、License 或其他 Commit

不要为了“让它能推上去”直接 Force Push。安全做法是：

1. Clone 远端仓库到一个新目录；
2. 把原项目需要纳入版本管理的文件复制进去；
3. 检查 `.gitignore` 和 `git status`；
4. 正常 Commit、Push，并通过 PR 合并。

如果必须合并两套不相关历史，`--allow-unrelated-histories` 需要单独评估冲突和保留规则；它不是初始化仓库时的默认步骤。

---

# 第三部分：Remote 管理

## 8. Remote 是什么

Remote 是本地仓库保存的一组“远程仓库名称和地址”。默认名称通常是 `origin`，但名称可以自定义。

查看：

```bash
git remote -v
git remote show origin
```

`git remote -v` 只展示地址；`git remote show origin` 还能展示默认分支、跟踪关系和已知远端分支。

## 9. 添加、修改、重命名和删除 Remote

### 9.1 添加

```bash
git remote add origin git@github.com:organization/repository.git
```

如果提示 `remote origin already exists`，先查看现有地址，不要重复添加：

```bash
git remote -v
```

### 9.2 修改地址

```bash
git remote set-url origin git@github.com:organization/new-repository.git
git remote -v
```

适合仓库迁移、组织更名或 SSH/HTTPS 切换。

### 9.3 重命名

```bash
git remote rename origin upstream
git remote -v
```

Fork 工作流常把原项目称为 `upstream`，把自己的 Fork 称为 `origin`：

```bash
git remote add origin git@github.com:your-name/repository.git
```

### 9.4 取消本地关联

```bash
git remote remove origin
git remote -v
```

> [!important] `remote remove` 不会删除 GitHub 仓库
> `git remote remove origin` 只删除当前本地仓库中的地址配置。本地文件、本地 Commit 和 GitHub 上的仓库都仍然存在。以后可以用 `git remote add origin ...` 重新关联。

## 10. 永久删除 GitHub 仓库

⛔ 这是服务器端的永久性管理操作，不是 Git 日常命令。

GitHub 网页路径通常为：

```text
Repository
→ Settings
→ General
→ Danger Zone
→ Delete this repository
```

删除前必须完成：

1. 确认自己打开的是正确的组织、仓库和环境；
2. 确认有管理员权限和明确删除授权；
3. 通知协作者，确认无人仍依赖 Issues、PR、Actions、Packages 或 Release；
4. 创建可验证的本地镜像或组织级备份；
5. 记录删除原因和替代仓库地址；
6. 按 GitHub 页面要求再次输入完整仓库名确认。

> [!danger] 两类“删除”必须严格区分
> `git remote remove origin` 是本地取消关联，通常可逆；GitHub Danger Zone 的 Delete repository 是删除云端仓库及其平台数据，影响所有协作者。不要因为只想换地址而删除 GitHub 仓库。

---

# 第四部分：日常开发闭环

> [!tip] 需要按实际场景直接操作
> 如果你现在要执行Clone、更新代码、创建分支、Commit、Push、本地Merge或解决冲突，请先看[[(260831) Git日常工作流——拉取、提交、推送、合并与冲突处理]]。该文档使用“注释＋命令＋执行前后效果”解释日常流程。

## 11. 开工前更新本地开发主线

```bash
git switch develop
git status
git fetch origin
git pull --ff-only origin develop
```

各命令的职责：

- `switch`：切换到开发主线；
- `status`：确认没有会被切换影响的未提交修改；
- `fetch`：更新远端引用，不自动修改工作区；
- `pull --ff-only`：只有可以快进时才更新，出现分叉时停下来处理，不擅自生成 Merge Commit。

> [!rule] 本团队默认
> 新任务从最新 `develop` 创建短期分支。`main` 保存已发布或已验收的稳定代码，`develop` 汇总下一版本的开发成果。

## 12. 创建和切换分支

创建并切换：

```bash
git switch -c feat/user-login
```

切换已有分支：

```bash
git switch develop
```

查看分支：

```bash
git branch
git branch -a
git branch -vv
```

推荐分支前缀：

| 前缀 | 用途 | 示例 |
|---|---|---|
| `feat/` | 新功能或新能力 | `feat/task-import` |
| `fix/` | 普通缺陷修复 | `fix/socket-timeout` |
| `test/` | 独立测试或验证工作 | `test/recovery-scenarios` |
| `docs/` | 纯文档任务 | `docs/git-handbook` |
| `hotfix/` | 已发布稳定版的紧急修复 | `hotfix/startup-crash` |

分支名使用简短、可搜索的英文小写单词和连字符；一个分支对应一个明确任务。不要使用 `new`、`temp`、`test1`、姓名拼音或日期作为唯一含义。

更完整的分支和 PR 规则：[[(260828) 机器人项目分支策略与Pull Request实操]]

## 13. 开发中检查修改

```bash
git status
git diff
git diff --cached
git log --oneline --graph --decorate --all
```

查看单个 Commit：

```bash
git show <sha>
```

查看某文件的历史：

```bash
git log --oneline -- <file>
```

`git status` 应在 Add 前、Commit 前、Pull 前和 Push 前反复查看。它不是故障命令，而是 Git 日常操作的仪表盘。

## 14. Add：只暂存准备提交的内容

暂存指定文件：

```bash
git add path/to/file
```

交互式选择修改块：

```bash
git add -p
```

检查已暂存内容：

```bash
git diff --cached
```

取消暂存但保留工作区内容：

```bash
git restore --staged path/to/file
```

不要习惯性在未检查时使用 `git add .`。它可能把日志、临时配置、凭据或与本任务无关的修改一起放入暂存区。

## 15. Commit：形成一个可审核的逻辑单元

推荐格式：

```text
<type>(<scope>): <summary>
```

常见类型：

| Type | 含义 |
|---|---|
| `feat` | 新功能 |
| `fix` | 缺陷修复 |
| `test` | 测试变更 |
| `docs` | 文档变更 |
| `refactor` | 不改变外部行为的重构 |
| `perf` | 性能改进 |
| `build` | 构建系统或依赖变更 |
| `ci` | CI配置变更 |
| `chore` | 其他维护工作 |

示例：

```text
feat(auth): 增加用户登录
fix(api): 修复请求超时后的连接泄漏
docs(git): 增加分支操作说明
test(parser): 补充空输入测试
```

创建 Commit：

```bash
git commit -m "fix(api): 修复请求超时后的连接泄漏"
```

复杂修改使用编辑器填写正文：

```bash
git commit
```

正文重点回答：为什么改、关键边界是什么、如何验证。不要把终端全过程、聊天记录或无关背景全部复制进 Commit Message。

### 15.1 什么时候应该 Commit

Commit 不按代码行数、文件数或工作时长机械划分，而按一个逻辑目的划分。一个合格 Commit 应当：

- 能用一句话准确说明；
- 只解决一个主要问题；
- 可以独立 Review；
- 在合理范围内可以独立验证；
- 需要时可以独立 Revert；
- 不混入格式化、调试垃圾或另一个需求。

以下情况通常应该拆开：

- 新功能和无关 Bug 修复；
- 行为修改和全仓库格式化；
- 依赖升级和业务功能；
- 自动生成文件和手写源码；
- 两个可以分别回退的模块修改。

详细规范：[[(260828) Git Commit粒度与提交信息规范]]

## 16. 修改最后一次未 Push 的 Commit

补充遗漏文件：

```bash
git add path/to/missed-file
git commit --amend --no-edit
```

只修改 Message：

```bash
git commit --amend
```

🟡 `--amend` 会创建一个新的 Commit 并替换当前分支上的最后一个 Commit，因此 SHA 会改变。只对尚未 Push、或确认无人依赖的个人分支使用。

## 17. Push 与 Upstream

第一次推送新分支：

```bash
git push -u origin feat/user-login
```

`-u` 建立本地分支与远端分支的跟踪关系。之后通常只需：

```bash
git push
```

推送前检查：

```bash
git status
git log --oneline --decorate -n 10
git branch -vv
```

> [!rule] 本团队默认
> 不直接 Push 到 `main` 和 `develop`。开发者推送短期分支，通过 Pull Request 合入受保护分支。

## 18. Pull Request 与 Review

典型流程：

```text
本地短期分支
→ Push到GitHub
→ 创建Pull Request
→ 自动检查
→ 同伴Review
→ 修改并再次Push
→ 检查通过
→ 合并
→ 删除短期分支
```

PR 描述至少写清：

1. 修改了什么；
2. 为什么修改；
3. 如何验证；
4. 有哪些风险和未覆盖边界；
5. 是否涉及配置、部署、数据迁移或外部设备；
6. 关联 Issue、任务或 ADR。

### 18.1 团队默认合并策略

```text
短期分支 → develop：Squash Merge
develop → main：Release PR，默认不Squash
```

Squash Merge 会把一个短期分支的多个开发中 Commit 合成一个目标分支 Commit，使 `develop` 的历史更容易阅读。Release PR 保留已经整理好的版本演进信息。

本地也可以执行 `git merge --squash <branch>`，它只把合并结果放入暂存区，不生成 Merge Commit，随后需要手动 Commit。团队日常合并优先使用 GitHub PR 页面，以便保留 Review 和检查记录。

### 18.2 GitHub 网页合并后的清理

```bash
git switch develop
git pull --ff-only origin develop
git branch -d feat/user-login
git fetch --prune origin
```

先确认 PR 已合并和本地无未提交内容，再删除本地短期分支。

---

# 第五部分：Fetch、Pull、Merge、Rebase 与冲突

## 19. Fetch 和 Pull 的区别

### 19.1 Fetch：只更新远端引用

```bash
git fetch origin
```

它会更新 `origin/main`、`origin/develop` 等远端跟踪引用，不自动修改当前工作区，是观察远端变化的安全入口。

比较本地和远端：

```bash
git log --oneline --left-right develop...origin/develop
git diff develop..origin/develop
```

### 19.2 Pull：Fetch 后再整合

```bash
git pull --ff-only origin develop
```

`--ff-only` 表示只有当前分支可以直接快进时才成功。如果本地和远端都出现新 Commit，命令会停止，让开发者明确选择 Merge 或 Rebase。

不要在有未提交修改时随意 Pull。先 Commit、Stash，或明确处理工作区内容。

## 20. Merge：保留分支汇合关系

把指定分支合入当前分支：

```bash
git switch develop
git merge feat/user-login
```

始终先确认“当前分支是谁”。Merge 的含义是“把参数分支合到当前分支”，方向写反会污染错误分支。

合并发生冲突且暂时不继续：

```bash
git merge --abort
```

`--abort` 用于回到 Merge 开始前的状态，但如果 Merge 前工作区本来就很混乱，恢复可能不完整。因此 Merge 前先保持干净工作区。

## 21. Rebase：把个人分支的起点移到新基线

个人独占短期分支更新到最新开发主线：

```bash
git fetch origin
git switch feat/user-login
git rebase origin/develop
```

Rebase 会重新创建被移动的 Commit，SHA 会改变。它适合整理尚未共享、或明确由自己独占的短期分支，不适合随意重写团队共享历史。

冲突处理后继续：

```bash
git add <resolved-file>
git rebase --continue
```

放弃整个 Rebase：

```bash
git rebase --abort
```

> [!rule] 本团队默认
> 个人独占短期分支允许 Rebase；多人共享分支先沟通；`main` 和 `develop` 禁止 Rebase 和 Force Push。

## 22. 冲突处理流程

出现冲突时先查看：

```bash
git status
```

冲突文件中可能出现：

```text
<<<<<<< HEAD
当前分支内容
=======
合入分支内容
>>>>>>> other-branch
```

正确流程：

1. 理解两边修改意图，不是机械选择“保留当前”或“保留传入”；
2. 编辑为最终正确内容；
3. 删除全部冲突标记；
4. 运行相关格式化、编译和测试；
5. `git add` 已解决文件；
6. Merge 使用 `git commit`，Rebase 使用 `git rebase --continue`；
7. 再次检查 `git status` 和历史图。

VS Code 可以打开 Source Control / Merge Editor 辅助查看 Base、Current、Incoming 和 Result。界面按钮只是编辑工具，最终仍要由开发者判断业务上应该保留什么。

详细讲解：[[(260828) Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash]]

---

# 第六部分：临时保存与未提交内容撤销

## 23. Stash：临时收起工作区

保存已跟踪文件的修改：

```bash
git stash push -m "切换分支前临时保存登录页修改"
```

连同未跟踪文件一起保存：

```bash
git stash push -u -m "临时保存含新文件的修改"
```

查看列表和内容：

```bash
git stash list
git stash show -p "stash@{0}"
```

恢复但保留 Stash 记录：

```bash
git stash apply "stash@{0}"
```

恢复成功后删除记录：

```bash
git stash drop "stash@{0}"
```

恢复并在成功时自动删除记录：

```bash
git stash pop "stash@{0}"
```

> [!tip] Windows PowerShell 引号
> PowerShell 会把 `@{}` 识别为特殊语法。对 `stash@{0}` 加引号，例如 `git stash apply "stash@{0}"`。Bash 中加引号也同样有效，因此手册统一使用带引号写法。

Stash 不是长期备份，也不会默认包含未跟踪文件；`-u` 才包含未跟踪文件，忽略文件仍不包含。重要工作应及时形成可验证的 Commit 或备份分支。

## 24. Restore：处理工作区和暂存区

取消暂存，保留文件内容：

```bash
git restore --staged path/to/file
```

🔴 丢弃某个已跟踪文件的未提交修改：

```bash
git diff -- path/to/file
git restore path/to/file
```

从指定 Commit 取出某文件版本：

```bash
git restore --source=<sha> path/to/file
```

> [!danger] `git restore <file>` 可能不可恢复
> 它会用索引中的版本覆盖工作区中的未提交修改。未提交内容没有 Commit 和 Reflog 保护。执行前先看 `git diff -- <file>`；不确定时用 Stash、复制备份或先创建 Commit。

---

# 第七部分：撤销 Commit 与退回版本

## 25. 先判断是否已经 Push

```bash
git status
git branch -vv
git log --oneline --decorate -n 10
```

也可在 Fetch 后比较当前分支与上游：

```bash
git fetch origin
git log --oneline --left-right "HEAD...@{upstream}"
```

原则：

- 只存在本地、无人依赖的 Commit，可以谨慎修改历史；
- 已 Push 到共享分支的 Commit，优先 Revert，不 Reset 后强推；
- 不确定是否有人依赖时，按“已经共享”处理。

## 26. Reset 三种模式的准确区别

假设要撤销最后一个本地 Commit，目标写作 `HEAD~1`。

| 命令 | 分支指针 | 暂存区 | 工作区 | 典型用途 |
|---|---|---|---|---|
| `reset --soft` | 退回 | 保留 | 保留 | 重新组织 Commit，内容仍已暂存 |
| `reset --mixed` | 退回 | 取消暂存 | 保留 | 重新选择 Add 内容 |
| `reset --hard` | 退回 | 覆盖 | 覆盖已跟踪修改 | 明确丢弃本地历史和已跟踪修改 |

### 26.1 Soft：撤销 Commit，保留为已暂存

```bash
git reset --soft HEAD~1
git status
git diff --cached
```

结果：Commit 被撤销，暂存区保留，工作区保留。适合把最后一次未 Push 的 Commit 拆分、合并或重新填写内容。

### 26.2 Mixed：撤销 Commit，保留在工作区

```bash
git reset --mixed HEAD~1
git status
git diff
```

`--mixed` 是 `git reset` 的默认模式。结果：Commit 被撤销，暂存区取消，工作区保留。适合重新选择哪些修改进入下一次 Commit。

### 26.3 Hard：分支、暂存区和已跟踪工作区一起退回

🔴 执行前：

```bash
git status
git branch --show-current
git log --oneline --decorate -n 10
git branch backup/before-hard-reset
```

确认目标 SHA 后才执行：

```bash
git reset --hard <sha>
```

结果：分支指针退回，暂存区被目标 Commit 覆盖，已跟踪文件的工作区修改被覆盖。

> [!danger] Hard Reset 的边界
> `git reset --hard` 不会自动清理普通未跟踪文件，但会丢弃已跟踪文件的未提交修改。Commit 通常可以暂时从 Reflog 找回；从未提交过的工作区内容通常不能依靠 Reflog 恢复。不要把 Hard Reset 当成普通“更新代码”命令。

## 27. Revert：安全撤销已经共享的 Commit

```bash
git switch develop
git pull --ff-only origin develop
git revert <sha>
git push
```

Revert 不删除原 Commit，而是创建一个新的反向 Commit。它保留公共历史，适合已经 Push、已经合并或已被其他人依赖的修改。

如果 Revert 冲突：

```bash
git status
git add <resolved-file>
git revert --continue
```

放弃：

```bash
git revert --abort
```

Revert Merge Commit 需要选择 Mainline，例如 `git revert -m 1 <merge-sha>`。`-m 1` 的含义依赖该 Merge 的父提交顺序；不确定时不要猜，应先用 `git show <merge-sha>` 核对并让熟悉历史的人 Review。

## 28. Reflog：找回移动前的本地引用

查看 HEAD 和分支在本机的移动记录：

```bash
git reflog
```

找到误操作前的 Commit SHA 后，优先创建恢复分支：

```bash
git branch recovery/found-commit <sha>
git show <sha>
git log --oneline --decorate recovery/found-commit -n 10
```

也可以直接切换到新恢复分支：

```bash
git switch -c recovery/found-commit <sha>
```

确认内容、测试结果和正确目标分支后，再通过 Merge、Cherry-pick 或 PR 恢复所需修改。

> [!warning] 找到 SHA 后不要立刻再次 Hard Reset
> 先创建 `recovery/...` 分支把 Commit 固定下来。直接再次移动当前分支会增加误操作和判断成本。

### 28.1 恢复误删本地分支

```bash
git reflog
git branch recovery/deleted-branch <sha>
```

如果其他成员或远端仍有该分支，也可先 `git fetch` 后从远端引用重新创建。

### 28.2 Reflog 的限制

- Reflog 主要是本地记录，不等于团队级云端备份；
- 换电脑、重新 Clone 后，旧机器的 Reflog 不会自动出现；
- Reflog 条目会按 Git 的保留和清理策略过期；
- 从未进入 Git 对象库的未提交内容不能靠 Reflog 保证恢复；
- `git clean` 删除的纯未跟踪文件通常不在 Reflog 中。

---

# 第八部分：清理和团队级危险操作

## 29. Clean：删除未跟踪文件

永远先预览：

```bash
git clean -n
git clean -nd
```

- `-n`：预览将删除的未跟踪文件；
- `-d`：把未跟踪目录也纳入范围。

确认预览列表完全正确后，才考虑：

```bash
git clean -f
git clean -fd
```

> [!danger] Clean 删除的内容通常无法用 Reflog 恢复
> 未跟踪文件还没有进入 Commit 历史。`git clean -f` 会删除文件，`git clean -fd` 还会删除未跟踪目录。先备份仍有价值的文件，并逐项检查预览结果。

默认不推荐：

```bash
git clean -fdx
```

`-x` 会把被 `.gitignore` 忽略的文件也纳入删除范围，可能清除本地环境配置、构建缓存、下载数据和工具状态。只有在明确重建环境、已有备份并核对预览时才由负责人使用。

## 30. Force Push：重写远端分支

如果个人独占短期分支 Rebase 后确实需要更新远端，先检查：

```bash
git status
git branch -vv
git log --oneline --graph --decorate --all -n 30
git fetch origin
```

确认没有别人的新 Commit 后，使用：

```bash
git push --force-with-lease
```

`--force-with-lease` 会在远端分支不符合本地预期时拒绝覆盖，比 `--force` 多一层并发保护，但仍然是历史重写，不是绝对安全。

> [!danger] 团队规则
> 禁止对 `main` 和 `develop` Force Push。个人短期分支只有在确认无人共享、确实因 Rebase/Amend 需要时才使用 `--force-with-lease`。普通 Push 被拒绝时，先 Fetch 并理解分叉原因，不要立刻强推。

## 31. 删除本地分支

安全删除已合并分支：

```bash
git branch -d feat/user-login
```

强制删除未合并分支：

```bash
git branch backup/before-delete <branch>
git branch -D <branch>
```

🔴 `-D` 会跳过“尚未合并”的保护。执行前确认分支内容已经不需要，或先创建备份引用。误删后可尝试 Reflog 找回。

## 32. 删除远端分支

删除前先记录远端分支指向，并建立本地备份分支：

```bash
git fetch origin
git branch -r
git log --oneline --decorate -n 10 origin/<branch>
git branch backup/before-remote-branch-delete origin/<branch>
git push origin --delete <branch>
```

远端分支删除会删除服务器上的分支引用并影响所有协作者。短期分支通常在 PR 合并后删除；受保护的 `main`、`develop` 和 Release 分支不得随意删除。

如果删除错误且本地备份分支仍在，可以把它重新推送为原远端分支：

```bash
git push origin backup/before-remote-branch-delete:refs/heads/<branch>
```

恢复前先确认远端没有其他人已经创建同名新分支。只要某个本地分支、其他 Clone 或已知 SHA 仍指向原 Commit，通常可以重新建立分支；如果所有引用都丢失且服务端已经清理对象，则不能保证恢复。

清理本地已经失效的远端跟踪引用：

```bash
git fetch --prune origin
```

## 33. 删除 Tag

只删除本地 Tag 前，先确认远端仍有同名 Tag：

```bash
git ls-remote --tags origin v1.0.0
git tag -d v1.0.0
```

如果删错且远端 Tag 仍在，可以重新获取：

```bash
git fetch origin tag v1.0.0
```

删除远端 Tag 前，必须先确保本地仍保留并检查其内容：

```bash
git show v1.0.0
git push origin --delete refs/tags/v1.0.0
```

如果远端 Tag 被误删而本地原 Tag 仍在，可以恢复：

```bash
git push origin refs/tags/v1.0.0
```

正式版本 Tag 应视为不可移动、不可复用。已经发布的 Tag 发现错误时，通常发布新的 Patch 版本，而不是把同名 Tag 指向另一个 Commit。删除正式远端 Tag 必须由发布负责人确认影响。若本地、远端和其他 Clone 都不再保留原 Tag 引用，即使仍知道目标 Commit，也可能无法原样恢复 Annotated Tag 的说明、签名和 Tag 对象。

---

# 第九部分：常用进阶工具

## 34. Cherry-pick：选择性移植 Commit

把某个 Commit 应用到当前分支：

```bash
git switch <target-branch>
git status
git cherry-pick <sha>
```

发生冲突后：

```bash
git add <resolved-file>
git cherry-pick --continue
```

放弃：

```bash
git cherry-pick --abort
```

Cherry-pick 会创建内容相同但 SHA 不同的新 Commit。它适合把一个明确修复移到另一个维护分支，不应代替正常的分支合并，也不要反复移植同一修改造成重复历史。

## 35. Tag 与 Release

查看 Tag：

```bash
git tag --list
git show v1.0.0
```

创建带说明的 Annotated Tag：

```bash
git tag -a v1.0.0 -m "Release v1.0.0"
```

推送指定 Tag：

```bash
git push origin v1.0.0
```

Tag 是指向特定 Git 对象的版本标记；GitHub Release 是围绕 Tag 创建的发布页面，可包含说明、附件和下载入口。两者不是同一个对象。

版本发布、SemVer、RC、CHANGELOG 的完整规则：[[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]

## 36. Bisect：用二分法定位引入故障的 Commit

当已知某个旧版本正常、某个新版本异常：

```bash
git bisect start
git bisect bad
git bisect good <known-good-sha>
```

Git 会逐步检出中间 Commit。每轮测试后标记：

```bash
git bisect good
git bisect bad
```

定位完成后退出：

```bash
git bisect reset
```

开始前保持干净工作区。自动化测试稳定时可进一步使用 `git bisect run <test-command>`；测试存在随机性或依赖外部设备时，人工结论必须记录环境和证据。

## 37. Worktree：同时在不同目录使用多个分支

查看：

```bash
git worktree list
```

从 `main` 创建紧急修复分支和独立目录：

```bash
git worktree add ../repository-hotfix -b hotfix/urgent-fix main
```

完成并确认目录无保留内容后移除：

```bash
git -C ../repository-hotfix status
git worktree remove ../repository-hotfix
git worktree prune
```

`git worktree remove` 默认拒绝移除包含未提交修改的工作树；不要用 `--force` 绕过保护。仍应先检查目标 Worktree 的状态，并另行备份未跟踪、忽略但有价值的本地文件。已形成 Commit 的内容仍在仓库历史中；从未提交的本地内容不受 Reflog 保证。

Worktree 适合当前功能开发未结束、又必须并行处理 Hotfix 的情况。它比来回 Stash 和 Switch 更清晰，但同一个本地分支不能同时在两个 Worktree 中检出。

## 38. Submodule 的边界

Submodule 用一个仓库记录另一个仓库的特定 Commit，适合确实需要独立版本历史和独立发布周期的外部组件。它会增加 Clone、更新、CI 和新成员操作复杂度。

本手册不展开 Submodule。不要仅仅为了“把目录拆开”就使用；采用前应形成架构决策，明确所有权、版本更新、递归 Clone、CI 和发布方式。

技术决策记录方法：[[(260828) ADR技术决策记录与机器人项目知识沉淀]]

---

# 第十部分：按场景执行

## 39. 场景一：第一次加入已有项目

```bash
git clone git@github.com:organization/repository.git
cd repository
git remote -v
git branch -a
git switch develop
git pull --ff-only origin develop
git switch -c feat/my-task
```

然后阅读 README、CONTRIBUTING、开发环境说明和团队分支规则，再开始修改。

## 40. 场景二：开发一个新功能

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feat/task-import
```

开发和验证后：

```bash
git status
git diff
git add -p
git diff --cached
git commit -m "feat(task): 增加任务导入"
git push -u origin feat/task-import
```

随后在 GitHub 创建 PR 到 `develop`，等待自动检查和 Review，通过后 Squash Merge。

## 41. 场景三：修复普通 Bug

```bash
git switch develop
git pull --ff-only origin develop
git switch -c fix/socket-timeout
```

修复应包括可复现证据、根因、回归测试和边界说明。提交：

```bash
git add -p
git commit -m "fix(socket): 修复等待响应时超时失效"
git push -u origin fix/socket-timeout
```

## 42. 场景四：稳定版本发生紧急故障

先由负责人确认 Hotfix 基线和发布范围：

```bash
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c hotfix/startup-crash
```

完成修复、测试和 PR 后，将 Hotfix 合回发布主线；还要确保修复同步回 `develop`，避免下个版本重新引入故障。版本号和 Tag 按发布规范处理。

## 43. 场景五：最后一个 Commit 错了，但没有 Push

只漏文件或 Message：

```bash
git add <missed-file>
git commit --amend
```

需要重新拆分暂存内容：

```bash
git reset --mixed HEAD~1
git status
git add -p
git commit
```

执行前确认 Commit 确实未共享。

## 44. 场景六：错误 Commit 已经 Push

共享分支优先创建反向 Commit：

```bash
git pull --ff-only
git revert <sha>
git push
```

不要通过 `reset --hard` 后 Force Push 抹除别人已经获取的历史。

## 45. 场景七：误执行 `reset --hard`

立即停止继续改历史，先查看：

```bash
git reflog
```

找到原 SHA 后固定：

```bash
git branch recovery/before-reset <sha>
git show <sha>
```

确认恢复分支内容后再决定 Merge、Cherry-pick 或 PR。Reflog 能帮助找回 Commit，但不能保证找回 Hard Reset 覆盖的、从未提交过的工作区修改。

## 46. 场景八：本地已有代码接入 GitHub

远端为空时，按第 7.1 节初始化、检查 `.gitignore`、创建首个 Commit、添加 Remote 并 Push。

远端已有内容时，Clone 到新目录后迁移项目文件，避免无授权 Force Push 或草率合并不相关历史。

## 47. 场景九：更换 GitHub 仓库地址

```bash
git remote -v
git remote set-url origin git@github.com:organization/new-repository.git
git remote -v
git fetch origin
git remote show origin
```

在 Push 前确认新仓库属于正确组织、权限正确、默认分支和保护规则已经配置。

## 48. 场景十：只取消本地与云端的关联

```bash
git remote -v
git remote remove origin
git remote -v
```

这不会删除本地历史，也不会删除 GitHub 仓库。需要恢复时：

```bash
git remote add origin git@github.com:organization/repository.git
git fetch origin
```

## 49. 场景十一：需要临时切换任务，但当前修改不能提交

```bash
git status
git stash push -u -m "暂停当前任务，处理紧急修复"
git switch <other-branch>
```

返回原分支后：

```bash
git switch <original-branch>
git stash list
git stash apply "stash@{0}"
git status
```

确认恢复正确后再删除该 Stash。

---

# 第十一部分：团队默认规则摘要

> [!rule] 身份与权限
> 1. 每位成员使用个人 Git 身份和个人 GitHub 账号；不共享私钥、Token 或账号密码。
> 2. `main` 和 `develop` 开启分支保护，禁止直接 Push、Force Push 和随意删除。
> 3. 影响共享远端、Release 或仓库本体的危险操作必须先沟通并获得明确授权。

> [!rule] 分支与Pull Request
> 1. 普通任务从最新 `develop` 创建短期分支。
> 2. 使用 `feat/`、`fix/`、`test/`、`docs/`、`hotfix/` 前缀。
> 3. 所有修改通过 Pull Request 合入受保护分支。
> 4. 短期分支进入 `develop` 默认使用 Squash Merge。
> 5. `develop` 进入 `main` 使用 Release PR，默认不 Squash。
> 6. 个人独占短期分支可以 Rebase；共享分支先沟通；`main/develop` 禁止 Rebase 和 Force Push。

> [!rule] Commit与恢复
> 1. 一个 Commit 只承担一个可独立说明、审核、验证和回退的逻辑目的。
> 2. Message 使用 `<type>(<scope>): <summary>`。
> 3. 已 Push 到共享分支的错误优先 Revert，不改写公共历史。
> 4. 危险操作前检查状态、分支、历史和 Remote，并创建备份分支。
> 5. Reflog 找到丢失 Commit 后，先创建 `recovery/` 分支，再处理恢复。

> [!rule] 文件与工程产物
> 1. 源码、必要配置、测试和文档进入 Git。
> 2. 密钥、Token、密码、个人配置、日志、缓存和构建产物不得进入普通 Git 历史。
> 3. 大型二进制、数据集、图片、视频、ROS bag 和模型按项目存储策略处理；需要版本化的大文件再评估 Git LFS。
> 4. 架构级决策写 ADR；对用户和部署有影响的版本变化写 CHANGELOG。
> 5. 正式版本使用不可移动的 Tag 和 GitHub Release。

---

# 第十二部分：Windows 与 Ubuntu/Linux 注意事项

## 50. 路径写法

Git 命令接受仓库内的正斜杠路径，跨平台文档推荐：

```bash
git add src/module/file.ts
```

含空格的路径统一加引号：

```bash
git add "docs/My Guide.md"
```

Windows PowerShell 的绝对路径可能写成：

```powershell
Set-Location "D:\Codes\example project"
```

Ubuntu/Linux Bash：

```bash
cd "/home/user/example project"
```

## 51. 大小写和换行符

Windows 文件系统通常不区分路径大小写，Linux 通常区分。不要同时创建只在大小写上不同的文件，例如：

```text
Config.yaml
config.yaml
```

换行符策略由项目 `.gitattributes` 统一管理，不要让每个人凭系统默认值反复改写整文件。出现全文件差异时先检查换行符和格式化工具，不要直接提交噪音。

## 52. PowerShell 特殊字符

- `stash@{0}` 要加引号；
- 含空格、方括号、花括号的路径或引用建议加引号；
- 不要把 Bash 专用语法原样粘贴到 PowerShell；
- 本手册中的纯 Git 命令除特别注明外可在两端使用。

---

# 第十三部分：专题文档索引

本手册用于快速操作；需要理解原理、团队决策和完整示例时，进入对应专题：

1. 基础概念、Branch、Tag、Release、Git Flow：
   [[(260828) Git与GitHub基础概念——分支、Tag、Release和Git Flow]]
2. 分支保护、PR、Review和双主线：
   [[(260828) 机器人项目分支策略与Pull Request实操]]
3. Commit粒度和Message正文：
   [[(260828) Git Commit粒度与提交信息规范]]
4. Fetch、Pull、Merge、Rebase、Squash和冲突：
   [[(260828) Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash]]
5. SemVer、RC、Tag、Release和CHANGELOG：
   [[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]
6. CI/CD和受控部署：
   [[(260828) 机器人项目CI-CD与机器人代码部署方案]]
7. ROS 2源码、colcon构建和机器人部署：
   [[(260828) ROS2项目的Git源码管理、colcon构建与机器人部署]]
8. `.gitignore`、已跟踪文件和Git LFS：
   [[(260828) gitignore、已跟踪文件清理与Git LFS实操]]
9. ADR和工程知识沉淀：
   [[(260828) ADR技术决策记录与机器人项目知识沉淀]]

---

# 第十四部分：官方参考

## 53. Git 官方文档

- 记录修改：<https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository>
- Git引用、Branch和HEAD：<https://git-scm.com/book/en/v2/Git-Internals-Git-References>
- `git-switch`：<https://git-scm.com/docs/git-switch>
- `git-remote`：<https://git-scm.com/docs/git-remote>
- `git-fetch`：<https://git-scm.com/docs/git-fetch>
- `git-pull`：<https://git-scm.com/docs/git-pull>
- `git-merge`：<https://git-scm.com/docs/git-merge>
- `git-rebase`：<https://git-scm.com/docs/git-rebase>
- `git-reset`：<https://git-scm.com/docs/git-reset>
- `git-restore`：<https://git-scm.com/docs/git-restore>
- `git-revert`：<https://git-scm.com/docs/git-revert>
- `git-reflog`：<https://git-scm.com/docs/git-reflog>
- `git-stash`：<https://git-scm.com/docs/git-stash>
- `git-clean`：<https://git-scm.com/docs/git-clean>
- `git-cherry-pick`：<https://git-scm.com/docs/git-cherry-pick>
- `git-bisect`：<https://git-scm.com/docs/git-bisect>
- `git-worktree`：<https://git-scm.com/docs/git-worktree>
- Tag：<https://git-scm.com/book/en/v2/Git-Basics-Tagging>
- `.gitignore`：<https://git-scm.com/docs/gitignore>
- `git-rm`：<https://git-scm.com/docs/git-rm>

## 54. GitHub 与版本规范

- GitHub Flow：<https://docs.github.com/en/get-started/using-github/github-flow>
- Pull Request：<https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests>
- GitHub合并方式：<https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-pull-requests/about-merge-methods-on-github>
- GitHub Release：<https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases>
- Git LFS：<https://git-lfs.com/>
- Semantic Versioning：<https://semver.org/>

---

# 结语

一套可靠的 Git 协作方式，不是记住最多的命令，而是始终知道：自己在哪个分支、哪些内容尚未提交、历史是否已经共享、当前操作会改变什么、出错后依靠什么恢复。

日常工作优先保持流程简单：

```text
更新develop
→ 创建短期分支
→ 小步开发和验证
→ 形成逻辑清晰的Commit
→ Push短期分支
→ Pull Request与Review
→ 自动检查通过
→ 合并并清理分支
```

遇到事故时先停下来获取证据。先 `status`、`log`、`reflog` 和备份分支，再决定 Restore、Reset、Revert 或恢复分支；不要用第二次高风险操作去掩盖第一次误操作。
