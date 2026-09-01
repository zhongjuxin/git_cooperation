---
title: Git与GitHub基础概念——分支、Tag、Release和Git Flow
date: 2026-08-28
tags:
  - Git
  - GitHub
  - 机器人项目
  - 版本管理
status: draft
---

# Git与GitHub基础概念——分支、Tag、Release和Git Flow

## 先说结论

Git、GitHub、Commit、分支、Tag 和 Release 不是同一个东西：

```text
Git                 本地版本控制工具
GitHub              托管Git仓库和协作流程的平台
Commit              一次有说明、有作者的代码快照
Branch              指向某条开发线最新Commit的可移动指针
Tag                 指向某个固定历史点的版本标记
GitHub Release      围绕某个Tag创建的发布页面、说明和附件
Pull Request        提议把一个分支的修改合并到另一个分支
Git Flow            一类分支协作模型，不是Git内置的唯一标准
```

本机器人项目推荐使用轻量双主线：

```text
feat/fix/test/docs/hotfix短期分支
              ↓ Pull Request
           develop
              ↓ 集成与真机验证
             main
              ↓ 固定版本
        Tag + GitHub Release
```

其中：

- `develop` 表示已经完成个人检查、等待集成或真机验证的版本；
- `main` 表示已经完成真机验证、允许正式部署和回退的稳定版本；
- Tag 用于确定“机器人运行的究竟是哪一个Commit”；
- Release 用于向人说明这个版本增加了什么、修复了什么、如何部署和回退。

---

## 1. Git是什么

Git 是一个分布式版本控制系统。它负责记录文件随时间发生的变化，并允许开发者：

- 查看谁修改了什么；
- 比较两个版本；
- 创建独立开发分支；
- 合并多人修改；
- 回到已知版本；
- 给稳定版本打标记；
- 在没有网络时继续提交本地历史。

“分布式”意味着每个完整克隆通常都保存仓库历史，而不是只能依赖一台中央服务器。

Git 本身不等于 GitHub。即使完全没有 GitHub，也可以在本地使用 Git。

---

## 2. GitHub是什么

GitHub 是托管 Git 仓库并提供团队协作能力的平台。除了保存远程仓库，还提供：

- Pull Request；
- Code Review；
- 分支保护；
- Issue；
- GitHub Actions；
- Release；
- 权限和成员管理；
- Web页面上的提交、差异和历史查看。

可以这样理解：

```text
Git = 版本控制发动机
GitHub = 托管、协作和自动化平台
```

开发者在电脑上使用 Git，把自己的分支推送到 GitHub；团队在 GitHub 上审查、讨论和合并。

---

## 3. 工作区、暂存区和Commit

Git 日常操作涉及三个主要区域：

```text
工作区 Working Tree
    ↓ git add
暂存区 Staging Area / Index
    ↓ git commit
本地仓库 Commit History
    ↓ git push
GitHub远程仓库
```

### 工作区

当前磁盘上能够直接编辑的文件。

### 暂存区

准备进入“下一次 Commit”的内容。`git add` 不是上传，它只是把选中的修改放进暂存区。

### Commit

Commit 是一次带有作者、时间、说明和父提交关系的项目快照。

```bash
git add path/to/file
git commit -m "fix(supervisor): 修复4109计数错误"
```

`git commit` 默认只提交暂存区中的内容，不会自动把工作区所有修改都提交。

---

## 4. Branch是什么

Branch 是指向一条开发线最新 Commit 的可移动引用。

例如：

```text
A---B---C  main
         \
          D---E  feat/left-arm-capture
```

功能分支创建新 Commit 后，分支指针从 D 移动到 E。`main` 仍然停留在 C，不受未合并功能影响。

创建并切换分支：

```bash
git switch -c feat/left-arm-capture develop
```

分支不是完整复制一份工程目录。它主要是 Git 中指向提交历史的引用，因此创建很快。

### HEAD是什么

`HEAD` 通常指向当前检出的分支。

```text
HEAD → feat/left-arm-capture → Commit E
```

当前执行 `git commit` 时，Commit 会加到 `HEAD` 所在分支上。

---

## 5. Tag是什么

Tag 是为仓库历史中的某一个固定点取名字，通常用来标记发布版本。

```text
main: A---B---C---D
                 ↑
               v0.7.0
```

分支通常会随着新 Commit 向前移动；正式 Tag 原则上不移动。

### 两类Tag

Git 支持两类 Tag：

1. Lightweight Tag：只是指向某个 Commit 的简单引用；
2. Annotated Tag：包含创建人、时间、说明，还可以签名和验证。

正式发布建议使用 Annotated Tag：

```bash
git tag -a v0.7.0 -m "机器人项目v0.7.0"
git push origin v0.7.0
```

普通 `git push` 默认不会自动推送新建的 Tag，因此应显式推送。

查看 Tag：

```bash
git tag --list
git show v0.7.0
```

### Tag不是命令版本号

严格的语义化版本字符串是：

```text
0.7.0
```

项目通常把 Git Tag 命名为：

```text
v0.7.0
```

前面的 `v` 是常见 Tag 命名习惯，不属于严格 SemVer 数字部分。

### 检出Tag时的Detached HEAD

```bash
git switch --detach v0.7.0
```

这通常进入 detached HEAD。它适合查看和运行历史版本，不适合直接继续长期开发。

如果需要基于旧版本修复，应创建新分支：

```bash
git switch -c hotfix/fuwei-timeout v0.7.0
```

---

## 6. GitHub Release是什么

GitHub Release 是建立在 Tag 上的发布页面。

它可以包含：

- 版本名称；
- Release Notes；
- 新增、修改和修复内容；
- 已知问题；
- 部署方法；
- 回滚版本；
- 构建产物或其他附件；
- 自动生成的源码 ZIP/tar.gz。

Tag 和 Release 的区别：

```text
Tag                  Git原生对象/引用，标记固定历史点
GitHub Release       GitHub平台围绕Tag建立的发布说明和附件
```

可以只有 Tag，没有 Release；也可以先存在 Tag，之后再建立 Release。

对于机器人项目，推荐正式版本同时具备：

```text
main中的稳定Commit
+ Annotated Tag
+ CHANGELOG.md条目
+ GitHub Release说明
+ 部署记录
```

---

## 7. Pull Request是什么

Pull Request，简称 PR，是在 GitHub 上提出：

> 请审查我这个来源分支的修改，并在满足条件后合并到目标分支。

例如：

```text
来源分支 head: feat/left-arm-capture
目标分支 base: develop
```

PR 提供：

- 修改差异；
- Commit 列表；
- 评论和讨论；
- 审核结果；
- 自动检查状态；
- 冲突提示；
- 合并按钮。

创建 PR 不等于已经合并，也不等于已经部署到机器人。

---

## 8. Git Flow是什么

“Git Flow”通常指一种分支工作流思想，不是 Git 自带的唯一标准，也不是必须安装的核心能力。

经典 Git Flow 常包含：

```text
main
develop
feature/*
release/*
hotfix/*
```

它适合发布周期明显、需要同时维护多个版本的大型项目，但对于小团队可能显得繁琐。

Git 官方的 `gitworkflows` 文档也指出，完整而复杂的工作流在较小项目中通常并非必需。

---

## 9. GitHub Flow是什么

GitHub Flow 是更轻量的协作方式：

```text
默认分支
→ 创建主题分支
→ Commit并Push
→ 创建PR
→ Review和自动检查
→ 合并
→ 删除短期分支
```

它通常只有一个长期默认分支。

机器人项目有一个特殊约束：离线测试通过不代表真机验证通过。如果所有 PR 直接进入 `main`，`main` 很难始终保持“真机稳定版”的含义。

因此本项目在 GitHub Flow 的基础上增加 `develop`，形成轻量双主线。

---

## 10. 本机器人项目采用什么

采用：

```text
轻量双主线
```

不采用完整 Git Flow 中长期存在的 `release/*` 等复杂分支。

### main

- 已完成真机验证；
- 允许正式部署；
- 存在明确回滚点；
- 禁止直接 Push；
- 通过 Release PR 从 `develop` 合入。

### develop

- 日常集成分支；
- 代码至少通过个人检查和离线检查；
- 可以包含等待真机验证的功能；
- 禁止直接 Push；
- 短期分支通过 PR 合入。

### 短期分支

第一阶段保留：

```text
feat/
fix/
test/
docs/
hotfix/
```

具体规则见：

[[(260828) 机器人项目分支策略与Pull Request实操]]

---

## 11. 一个完整例子

开发左臂结构光拍摄模块：

```text
1. 从develop创建feat/left-arm-structured-light
2. 完成源码、测试和文档修改
3. 创建多个本地Commit
4. Push到GitHub
5. 创建PR：feat/... → develop
6. 审核并Squash Merge
7. develop形成候选版本v0.8.0-rc.1
8. 部署机器人进行真机验证
9. 验证通过后develop → main
10. 在main稳定Commit创建Tag v0.8.0
11. 创建GitHub Release v0.8.0
12. 机器人部署并记录Tag和Commit SHA
```

---

## 12. 常见误解

### Commit等于Push吗

不是。Commit 先进入本地仓库；Push 才把本地提交发送到远端。

### Push等于Pull Request吗

不是。Push 只是上传分支；PR 是在 GitHub 上提出合并和审查。

### Pull Request等于已经合并吗

不是。PR 可能仍在讨论、等待检查、存在冲突或被关闭。

### Tag会随main自动向前移动吗

不会。Tag 应固定指向创建时的历史点。

### 创建Tag后普通Push会自动上传吗

默认不会，需显式推送 Tag。

### GitHub Release就是Git Tag吗

不是。Release 基于 Tag，但属于 GitHub 平台的发布包装层。

### Git Flow是Git官方强制流程吗

不是。它是一类团队协作模型，应根据项目规模选择。

---

## 官方参考资料

- [Git记录修改：工作区、暂存区与Commit](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)
- [Git引用：Branch与HEAD](https://git-scm.com/book/en/v2/Git-Internals-Git-References)
- [Git Tag](https://git-scm.com/book/en/v2/Git-Basics-Tagging)
- [Git官方工作流说明](https://git-scm.com/docs/gitworkflows)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [GitHub Pull Request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)
- [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

