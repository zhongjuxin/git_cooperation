# Git 协作与工程规范

本文件是项目内的完整解释版。日常只查命令时先看根目录 CONTRIBUTING.md；需要规则背景、异常处理、发布、回滚和危险操作时阅读本文件。

项目内最新的 PROJECT_RULES.md、已接受 ADR 和负责人明确要求优先于通用默认做法。本文不授权 Agent 擅自 Push、部署或破坏性操作。

## 1. 任务前

```bash
git status --short
git branch --show-current
git remote -v
```

阅读项目规则、README 和相关设计资料。工作区存在未知未提交、已暂存或未跟踪内容时先停止；不要自动 Stash、Reset、Clean、恢复、移动或删除。

## 2. 分支

多人、长期维护、部署或软硬件项目通常：

```text
main + develop + 短期分支
```

普通任务从最新 develop 创建；稳定版紧急修复从 main 创建 hotfix/*。小型个人项目可按项目约定只用 main + 短期分支。

命名：

```text
feat/<short-topic>
fix/<short-topic>
refactor/<short-topic>
test/<short-topic>
docs/<short-topic>
chore/<short-topic>
hotfix/<version-or-issue>
```

## 3. 修改、测试和 Commit

只做当前任务，避免无关重构。行为、接口、配置、部署或目录变化时同步文档。

至少执行：

```bash
git diff --check
git status
```

根据仓库已有配置运行 lint、typecheck、test 和 build。不能把没有执行的检查写成“通过”。

Commit 格式：

```text
<type>(<scope>): <中文简述>
```

一个 Commit 对应一个可以独立说明、审核、验证和回退的逻辑目的；代码、测试、必要配置和文档可以一起。不按文件数量机械拆分。

## 4. PR 和合并

Push、创建/更新 PR 和合并需要明确授权。PR 至少说明背景、修改、未修改、风险、验证、文档、版本影响和回滚方式。

普通短期分支默认通过 Squash and merge 合入 develop：一个 PR 的多个过程性 Commit 在 develop 中形成一个新的清晰 Commit。发布 PR 按发布流程保留历史关系。

## 5. 文档和记录

- PROJECT_RULES.md：项目红线和约定；
- CONTRIBUTING.md：贡献者最短流程；
- 本文件：完整解释；
- CHANGELOG.md：正式发布版本变化，不设置 [Unreleased]；
- docs/adr/：长期技术决策；
- docs/development/DEVELOPMENT_LOG.md：复杂调试和现场证据。

## 6. 版本与发布

版本遵循 MAJOR.MINOR.PATCH。普通合并不自动升级版本。

确定发布时才：

1. 汇总已合入的 PR、Commit、ADR 和测试；
2. 判断兼容性和版本号；
3. 更新版本源和 CHANGELOG；
4. 通过发布 PR；
5. 在正确的发布 Commit 上创建 Tag；
6. 经授权执行 Release 和部署。

## 7. 合并、冲突和恢复

- 更新共享分支优先使用 git pull --ff-only；
- 分叉时先用 git fetch 和 git log --graph 判断历史；
- Merge 冲突使用 git merge --abort 取消；
- Rebase 冲突使用 git rebase --abort 取消；
- 已共享历史优先 git revert，不用 Reset + Force Push；
- reset --hard、clean、Force Push、删除分支或 Tag 需要逐次确认；
- 误 Reset 后用 git reflog 找回 SHA，并先创建 recovery 分支。

详细命令和前后效果见 A 手册的专题参考/目录。
