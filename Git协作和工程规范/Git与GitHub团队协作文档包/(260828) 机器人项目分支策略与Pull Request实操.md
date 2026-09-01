---
title: 机器人项目分支策略与Pull Request实操
date: 2026-08-28
tags:
  - Git
  - GitHub
  - Pull-Request
  - 机器人项目
status: draft
---

# 机器人项目分支策略与Pull Request实操

## 先说结论

本项目采用：

```text
main + develop + 短期任务分支
```

第一版只保留五类短期分支：

| 前缀 | 用途 | 示例 |
|---|---|---|
| `feat/` | 新功能 | `feat/left-arm-capture` |
| `fix/` | 普通问题修复 | `fix/supervisor-errorflag` |
| `test/` | 纯测试和测试工具 | `test/gateway-timeout` |
| `docs/` | 完全不涉及代码行为的文档工作 | `docs/git-guideline` |
| `hotfix/` | 基于稳定 `main` 的现场紧急修复 | `hotfix/fuwei-timeout` |

不在第一版引入大量前缀。后续重构任务显著增多时，再增加 `refactor/`。

所有代码进入 `develop` 或 `main` 都通过 Pull Request，禁止直接 Push。

---

## 1. 为什么需要main和develop

机器人项目有两个不同的“完成”状态：

```text
开发完成 = 代码检查和离线测试完成
现场完成 = 真机运行和安全验证完成
```

因此：

### develop

用于日常集成：

- 功能分支通过 PR 合入；
- 至少完成语法检查、相关测试和人工审查；
- 可以等待真机验证；
- 不保证每个 Commit 都是正式部署版本。

### main

用于稳定发布：

- 真机验证通过；
- 具备部署说明；
- 具备回滚点；
- 对应正式 Tag 或即将创建正式 Tag；
- 不接收普通功能分支直接合入。

---

## 2. 短期分支怎么选择

### feat

新增外部可见能力：

```text
feat/arm-work-14
feat/left-arm-structured-light
feat/right-wrist-upload
```

### fix

修复现有行为：

```text
fix/supervisor-third-collision
fix/right-arm-fuwei-timeout
fix/aa1-gripper-order
```

### test

只有测试、仿真工具或测试基础设施变化时使用：

```text
test/supervisor-recovery-cases
```

如果测试只是某个功能的一部分，应直接放在对应 `feat/` 或 `fix/` 分支，不另外拆 `test/`。

### docs

只有本次任务完全不改变代码、配置和机器人行为时才使用：

```text
docs/arm-work-handover
docs/git-collaboration
```

如果开发功能时同时更新 README，仍使用 `feat/`，不需要再开 `docs/`。

因此“docs分支完全不需要吗”的答案是：

> 不是必需，但保留它有助于识别纯文档PR。它不会增加明显复杂度；不需要强迫每次文档修改都单独开分支。

### hotfix

只用于稳定 `main` 上的紧急问题：

```text
hotfix/gateway-lease-busy
```

hotfix 从 `main` 或正式 Tag 创建，修复后合入 `main`，随后必须同步回 `develop`。

---

## 3. 分支命名规则

使用：

```text
<type>/<short-description>
```

要求：

- 小写英文；
- 单词用短横线分隔；
- 能看出模块和目的；
- 不写开发者姓名；
- 不写“临时”“最终版”“new”“test1”等模糊名称；
- 一个分支只完成一个可描述任务。

正确：

```text
feat/left-arm-watch-pose
fix/arm-work-finish-timeout
docs/supervisor-operation
```

不推荐：

```text
ban-new
test1
new-code
final-final
临时修改
```

---

## 4. Pull Request是什么

Pull Request 是把来源分支变更提交给目标分支进行审查和合并的协作对象。

例如：

```text
head / compare：feat/left-arm-capture
base：develop
```

PR 中可以看到：

- 修改文件；
- 逐行差异；
- Commit；
- 自动检查；
- 审核评论；
- 冲突；
- 合并状态。

创建 PR 并不会自动把代码合并，也不会自动部署机器人。

---

## 5. 普通功能完整流程

### 5.1 更新本地develop

```bash
git switch develop
git fetch origin
git pull --ff-only origin develop
```

`--ff-only` 表示只接受可以快进的更新，避免在本地 `develop` 意外制造 Merge Commit。

### 5.2 创建功能分支

```bash
git switch -c feat/left-arm-capture
```

确认：

```bash
git status
git branch --show-current
```

### 5.3 开发、测试和Commit

```bash
git status
git diff
git add path/to/code path/to/test path/to/doc
git diff --cached
git commit -m "feat(left-arm): 增加结构光拍摄动作"
```

### 5.4 推送个人分支

```bash
git push -u origin feat/left-arm-capture
```

`-u` 会建立本地分支与远端分支的跟踪关系，后续可以直接 `git push`。

### 5.5 创建PR

GitHub页面中选择：

```text
base: develop
compare: feat/left-arm-capture
```

也可以使用 GitHub CLI：

```bash
gh pr create --base develop --head feat/left-arm-capture
```

### 5.6 审核与修改

审核人可以：

- Comment：普通评论；
- Approve：批准；
- Request changes：要求修改。

作者继续在同一分支修改并 Push，PR 会自动更新，不需要重新创建 PR。

### 5.7 合并

功能分支进入 `develop` 推荐：

```text
Squash and merge
```

将分支内多个开发过程 Commit 压缩成 `develop` 上一个清晰 Commit。

### 5.8 删除短期分支

远端合并后删除来源分支。

本地执行：

```bash
git switch develop
git pull --ff-only origin develop
git branch -d feat/left-arm-capture
git fetch --prune
```

---

## 6. Pull Request模板

```markdown
## 修改背景

当前问题是什么？为什么需要修改？

## 修改内容

- 修改了什么；
- 新增了什么；
- 删除了什么。

## 明确未修改

- 哪些相邻模块不在本次范围内；
- 是否未改变位姿、速度、动作顺序或控制权。

## 风险影响

- [ ] 机械臂位姿或速度
- [ ] 夹爪动作
- [ ] 碰撞等级
- [ ] Gateway控制权
- [ ] Supervisor恢复
- [ ] 作业点Claim/Finish
- [ ] 相机采集或上传
- [ ] ROS 2接口
- [ ] 配置兼容性

## 验证结果

- [ ] Python编译
- [ ] Shell语法检查
- [ ] YAML解析
- [ ] 单元测试
- [ ] 离线流程测试
- [ ] 真机测试
- [ ] 文档已更新

## 回滚方式

如何撤销修改？上一个稳定Tag是什么？

## AI辅助说明

使用了什么工具？人工检查了什么？
```

---

## 7. Review检查重点

审核人不只是看语法，应确认：

- 任务范围是否明确；
- 是否混入无关修改；
- 是否加入未经要求的复杂逻辑；
- 是否改变动作顺序；
- 是否改变机械臂位姿、速度、关节角、碰撞等级；
- 是否改变控制权和租约；
- 是否改变 Supervisor 的重试和恢复；
- 是否提交日志、照片、缓存、密码、Token；
- 是否存在测试和验证证据；
- 是否说明回滚方式；
- AI生成内容是否由提交者理解。

---

## 8. develop如何进入main

不把普通 `feat/` 分支直接合入 `main`。

推荐创建 Release PR：

```text
base: main
head: develop
title: release: v0.8.0
```

Release PR 应说明：

- 包含哪些功能和修复；
- 对应哪些 PR；
- 候选版本号；
- 真机测试结果；
- 已知问题；
- 配置变化；
- 回滚版本。

合并到 `main` 后创建正式 Annotated Tag 和 Release。

---

## 9. hotfix流程

```text
main或正式Tag
→ hotfix/xxx
→ 最小修改
→ 快速PR到main
→ 真机验证
→ PATCH版本Tag
→ 把hotfix同步到develop
```

示例：

```bash
git switch main
git pull --ff-only origin main
git switch -c hotfix/fuwei-timeout
```

修复发布后，不能忘记让 `develop` 包含相同修复，否则未来 `develop` 合并回 `main` 时可能再次引入旧问题。

---

## 10. 分支保护建议

### main

- 禁止直接 Push；
- 禁止 Force Push；
- 禁止删除；
- 必须通过 PR；
- 至少一名非作者审核；
- 必须解决 Review 对话；
- 必须通过必要检查；
- 只接受 Release PR 或 hotfix PR。

### develop

- 禁止直接 Push；
- 禁止 Force Push；
- 必须通过 PR；
- 至少一名非作者审核；
- 必须通过基础检查。

---

## 11. 常见问题

### 只有我一个人开发，还需要PR吗

仍建议使用。PR 不仅用于他人审核，也保存修改说明、测试证据和合并记录。人员不足时可以降低审批人数，但不能失去历史记录。

### 一个分支能完成多个需求吗

不建议。分支越大，Review、冲突、回滚和真机验证越困难。

### PR还没合并，能继续Push吗

可以。向同一来源分支 Push，PR 会自动更新。

### PR被要求修改，需要新建PR吗

不需要，在原分支修改并 Push。

### PR关闭后代码会消失吗

关闭只是停止合并提议；来源分支和 Commit 是否保留取决于分支是否删除。

### feat分支需要版本号吗

通常不需要。版本号在准备候选发布或正式发布时确定。

---

## 关联文档

- [[(260828) Git与GitHub基础概念——分支、Tag、Release和Git Flow]]
- [[(260828) Git Commit粒度与提交信息规范]]
- [[(260828) Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash]]
- [[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]

## 官方参考资料

- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
- [About Pull Requests](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests)
- [GitHub Merge Methods](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-pull-requests/about-merge-methods-on-github)
- [Git Branching and Merging](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging)

