---
title: Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash
date: 2026-08-28
tags:
  - Git
  - Merge
  - Rebase
  - 冲突处理
status: draft
---

# Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash

## 先说结论

先记住下面五句话：

```text
fetch   = 把远端新历史取回本地，但不自动改当前工作分支
pull    = 先fetch，再把远端分支整合进当前分支
merge   = 合并两条历史，通常保留分叉关系
rebase  = 把自己的Commit重新放到新基点上，会产生新的Commit ID
squash  = 把多个Commit内容合成较少的Commit
```

本项目推荐：

- 更新本地 `main`、`develop`：使用 `git pull --ff-only`；
- 更新个人短期分支：初学者优先 `fetch + merge`，熟悉 Git 后可使用 `fetch + rebase`；
- 功能 PR 合入 `develop`：GitHub 使用 Squash Merge；
- `develop` 合入 `main`：使用 Release PR，不使用 Squash；
- 禁止对已经共享的 `main`、`develop` 执行 Rebase 或 Force Push；
- 解决冲突后必须重新检查 Diff 和运行测试，不能只删除冲突标记。

---

## 1. 本地分支和远程跟踪分支

克隆远程仓库后，常见名称包括：

```text
develop                 本地分支
origin/develop          本地保存的远程develop状态
origin                  远程仓库名称
```

`origin/develop` 不是实时网络视图。它只代表上一次 fetch/pull 后本地知道的远程状态。

---

## 2. git fetch

```bash
git fetch origin
```

作用：

- 从远端取得新的 Commit、Tag 和引用；
- 更新 `origin/main`、`origin/develop` 等远程跟踪引用；
- 不自动把远端修改写进当前本地分支；
- 不自动修改当前工作区文件。

执行后可比较：

```bash
git log --oneline --graph --decorate --all
git diff develop..origin/develop
```

因此 fetch 是“先看清楚远端变化”的安全入口。

---

## 3. git pull

`git pull` 会先 fetch，再整合远端分支。

默认具体采用 Merge 还是 Rebase，受 Git 配置和命令参数影响。因此团队不建议只写一个含义模糊的：

```bash
git pull
```

推荐明确目的。

### 更新长期本地分支

```bash
git switch develop
git pull --ff-only origin develop
```

`--ff-only` 只允许快进。若本地 `develop` 有自己额外的 Commit，命令会停止，而不是偷偷产生一个 Merge Commit。

这可以暴露“有人直接在本地 develop 开发”的违规情况。

### Pull并使用Merge

```bash
git pull --no-rebase origin develop
```

### Pull并使用Rebase

```bash
git pull --rebase origin develop
```

为了理解发生了什么，排查问题时更推荐把它拆开：

```bash
git fetch origin
git merge origin/develop
```

或：

```bash
git fetch origin
git rebase origin/develop
```

---

## 4. Merge

Merge 把指定分支整合到当前分支。

```bash
git switch feat/left-arm-capture
git merge origin/develop
```

注意方向：

> 是把 `origin/develop` 合并进当前 `feat/left-arm-capture`。

### Fast-forward

如果当前分支没有独立 Commit：

```text
A---B  当前分支
     \
      C---D  origin/develop
```

可以直接把指针移动到 D，不需要额外 Merge Commit。

### Three-way Merge

如果双方都已有新 Commit：

```text
      C---D  feat
     /
A---B---E---F  develop
```

Merge 后可能形成：

```text
      C---D-----M
     /         /
A---B---E---F--
```

M 是 Merge Commit，有两个父提交。

优点：

- 保留真实分叉和合并关系；
- 不重写已有 Commit ID；
- 更适合共享分支。

代价：

- 频繁 Merge 可能让历史图复杂；
- 功能分支中会出现更新主线的 Merge Commit。

---

## 5. Rebase

Rebase 会把当前分支的一组 Commit 重新应用到新的基点。

执行前：

```text
      C---D  feat
     /
A---B---E---F  develop
```

```bash
git switch feat/left-arm-capture
git fetch origin
git rebase origin/develop
```

执行后：

```text
A---B---E---F---C'---D'  feat
```

`C'`、`D'` 内容可能与原 C、D 相近，但它们是新 Commit，ID 已变化。

优点：

- 个人分支历史更线性；
- PR 更容易阅读；
- 减少只为同步产生的 Merge Commit。

风险：

- 会重写 Commit；
- 已经 Push 的分支可能需要 Force Push；
- 其他人如果基于旧 Commit 开发，会产生复杂历史；
- 冲突可能按每个 Commit 逐次出现。

规则：

```text
个人独占短期分支        可以Rebase
多人共同使用的功能分支  谨慎，先沟通
develop/main            禁止Rebase和Force Push
```

---

## 6. Squash和Squash Merge

Squash 的目标是把多个开发过程 Commit 合并成较少的逻辑 Commit。

功能分支可能包含：

```text
尝试实现
修复语法
补测试
根据Review调整
修改文档
```

GitHub Squash Merge 后，`develop` 只得到一个新 Commit：

```text
feat(left-arm): 增加结构光拍摄流程
```

需要注意：Squash Merge 不是在目标分支上原样保留原来的多个 Commit；GitHub 会创建一个新的合并后 Commit。

### 为什么功能分支合入develop推荐Squash

- 开发过程可保留多个临时 Commit；
- `develop` 历史保持一条 PR 对应一个逻辑修改；
- 更容易按 PR 回滚；
- CHANGELOG 可以链接 PR；
- 不要求每个新人熟练进行交互式 Rebase。

### 为什么develop合入main不使用Squash

如果把整个 `develop` 发布历史每次都 Squash 成 `main` 的一个新 Commit，会让 `main` 与 `develop` 长期出现不同提交图，后续比较和同步更麻烦。

本项目建议使用 Release PR 的普通 Merge，把经过验证的 `develop` 历史纳入 `main`，然后在 `main` 创建正式 Tag。

---

## 7. 冲突为什么发生

Git 能自动合并大部分不同位置的修改。冲突通常出现在：

- 两个分支修改同一文件的同一片区域；
- 一边删除文件，另一边继续修改；
- 一边重命名，另一边修改旧路径；
- YAML、JSON、锁文件或生成文件被多人整体改写；
- 动作脚本中相邻步骤被不同人同时调整。

冲突不表示某个人一定做错了，只表示 Git 无法替团队决定最终业务含义。

---

## 8. 冲突标记

```text
<<<<<<< HEAD
当前分支内容
=======
另一分支内容
>>>>>>> origin/develop
```

含义：

- `<<<<<<< HEAD` 到 `=======`：当前分支一侧；
- `=======` 到 `>>>>>>>`：被合入或被重放基点一侧；
- 最终文件中不能留下这些标记。

不能机械地全部选择“接受当前”或“接受传入”，必须理解两边为什么修改。

---

## 9. Merge冲突处理

### 9.1 开始前

确保工作区干净：

```bash
git status
```

不要带着不相关的未提交修改开始合并。

### 9.2 执行Merge

```bash
git fetch origin
git merge origin/develop
```

### 9.3 查看冲突

```bash
git status
git diff --name-only --diff-filter=U
```

### 9.4 手工处理

打开文件，理解双方意图，合并成最终正确内容，删除冲突标记。

### 9.5 标记为已解决

```bash
git add path/to/resolved-file
```

这里的 `git add` 只是告诉 Git 冲突已解决并放入暂存区，还没有完成最终 Commit。

### 9.6 检查并完成

```bash
git diff --cached
git commit
```

### 9.7 放弃Merge

```bash
git merge --abort
```

如果合并开始前工作区就有复杂未提交修改，abort 不一定能够完美恢复，因此最重要的是合并前保持干净。

---

## 10. Rebase冲突处理

```bash
git fetch origin
git rebase origin/develop
```

发生冲突后：

```bash
git status
```

手工处理并执行：

```bash
git add path/to/resolved-file
git rebase --continue
```

Rebase 可能在重放下一个 Commit 时再次冲突，需要重复处理。

放弃：

```bash
git rebase --abort
```

如果确实要跳过当前 Commit：

```bash
git rebase --skip
```

`--skip` 会丢弃该 Commit 在新历史中的应用，不能因为冲突难解决就随便使用。

---

## 11. VS Code冲突编辑器

VS Code 通常提供：

```text
Accept Current
Accept Incoming
Accept Both
Compare Changes
Merge Editor
```

这些按钮只帮助编辑文本，不理解机器人业务。

对以下冲突必须由对应负责人确认：

- 机械臂位姿；
- 速度和关节角；
- 夹爪/J7顺序；
- Supervisor故障次数；
- Gateway控制权；
- Claim/Finish时序；
- 自动重放；
- 碰撞等级；
- ROS 2 QoS、Topic或消息结构。

---

## 12. 冲突后必须重新测试

冲突处理会创建一个之前没有单独存在过的新组合版本，因此必须重新验证。

最低检查：

```text
[ ] 文件中没有<<<<<<<、=======、>>>>>>>
[ ] git diff和git diff --cached已检查
[ ] Python编译通过
[ ] Shell bash -n通过
[ ] YAML可以解析
[ ] 相关单元测试通过
[ ] 动作顺序人工复核
[ ] 位姿和配置人工复核
[ ] 高风险修改安排真机测试
```

---

## 13. 本项目推荐命令

### 更新本地main/develop

```bash
git switch develop
git fetch origin
git pull --ff-only origin develop
```

### 新人更新个人分支：Merge方式

```bash
git switch feat/your-task
git fetch origin
git merge origin/develop
```

### 熟悉Git后更新个人分支：Rebase方式

```bash
git switch feat/your-task
git fetch origin
git rebase origin/develop
```

若分支已推送，Rebase 后通常需要：

```bash
git push --force-with-lease
```

只能用于确认由自己独占的短期分支，不能用于 `main` 或 `develop`。

---

## 14. 减少冲突的方法

- 一个分支只处理一个任务；
- 分支生命周期尽量短；
- 开始工作前更新 `develop`；
- 经常 fetch；
- 不多人同时重写同一个大文件；
- 配置按明确边界拆分；
- 生成文件不要人工同时修改；
- 大重构先通知团队并减少并行修改；
- PR 不长期堆积；
- 冲突由理解双方业务的人处理。

---

## 15. 常见问题

### fetch后为什么文件没变

因为 fetch 只更新远程跟踪引用，没有整合到当前分支。

### pull一定会产生Merge Commit吗

不一定。可能快进，也可能 Merge，配置为 Rebase 时还会 Rebase。

### Rebase会丢代码吗

正常使用不会主动丢失内容，但会重写 Commit。错误解决冲突、错误 `--skip` 或强推可能造成损失。

### Squash Merge后原Commit去哪了

目标分支得到新的 Squash Commit；原分支 Commit 仍可能存在，直到分支删除且对象变得不可达。

### 冲突时选Accept Both就行吗

不一定。接受双方可能导致同一动作执行两次、字段重复、条件互相矛盾，必须按业务合并。

---

## 关联文档

- [[(260828) 机器人项目分支策略与Pull Request实操]]
- [[(260828) Git Commit粒度与提交信息规范]]

## 官方参考资料

- [git fetch](https://git-scm.com/docs/git-fetch)
- [git pull](https://git-scm.com/docs/git-pull)
- [git merge](https://git-scm.com/docs/git-merge)
- [git rebase](https://git-scm.com/docs/git-rebase)
- [Git Basic Branching and Merging](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging)
- [GitHub Merge Methods](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-pull-requests/about-merge-methods-on-github)

