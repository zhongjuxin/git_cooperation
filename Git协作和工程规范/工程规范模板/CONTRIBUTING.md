# 贡献指南

感谢参与本工程。开始任何修改前，请先阅读：

- [Project Rules](PROJECT_RULES.md)
- [完整 Git 协作与工程规范](docs/engineering/GIT_WORKFLOW.md)
- [ADR 使用说明](docs/adr/README.md)

## 1. 开始任务

1. 阅读 `PROJECT_RULES.md` 的项目约定；
2. 执行 `git status --short`；
3. 工作区存在任何修改时停止并联系负责人；
4. 确认当前任务的目标、边界和验收方式；
5. 从正确基线创建短期分支。

禁止为了开始工作而自动 Stash、Reset、Clean、覆盖文件或混入其他人的修改。

## 2. 分支

个人轻量工程默认从 `main` 创建短期分支。多人、长期维护、部署或软硬件工程默认从 `develop` 创建普通短期分支。

常用前缀：

```text
feat/<topic>
fix/<topic>
hotfix/<topic>
refactor/<topic>
docs/<topic>
test/<topic>
chore/<topic>
```

稳定版本紧急修复从 `main` 创建 `hotfix/*`。合并后删除短期分支。

## 3. 修改

- 只修改完成当前目标所需内容；
- 不顺手加入无关功能或大范围重构；
- 遵循现有目录、命名和工具链；
- 使用方式、配置、接口、目录、部署或行为变化时同步更新文档；
- 发现长期架构决策时先提出 ADR 建议；
- 不提交秘密、日志、缓存、构建产物、数据集、模型和临时文件。

## 4. 检查

所有任务至少执行：

```bash
git diff --check
```

并检查任务范围、秘密信息、日志、大文件和生成物。根据项目约定和仓库已有配置运行 lint、typecheck、test、build 或其他检查，不擅自引入新的工具链。

相关测试和新测试必须通过。既有全仓库失败只有在能够证明与本次无关时才能放行，并在交付报告中列出命令、失败项和证据。

## 5. Commit

使用：

```text
<type>(<scope>): <summary>
```

常用类型：`feat`、`fix`、`refactor`、`docs`、`test`、`chore`。

每个 Commit 只表达一个逻辑变化。实现、不可分割的测试和必要文档可以放在同一 Commit；彼此独立的变化必须拆分。Commit 应能独立说明、审核和回退。

检查通过后可以自动创建本地 Commit。提交后汇报：

- Commit SHA；
- 修改摘要；
- 运行的检查；
- 既有失败及证据；
- 已知问题；
- 文档变化。

## 6. 远端协作

未经人工批准，不得：

- 添加或修改 Remote；
- Push；
- 创建远端分支；
- 创建或更新 Pull Request；
- 合并；
- 创建正式 Tag 或 Release；
- 部署。

多人项目应使用项目的 Pull Request 模板，由至少一名非作者审核。完整审核要求见 [Git 协作与工程规范](docs/engineering/GIT_WORKFLOW.md#10-pull-request-和审核)。

## 7. 版本和发布

根目录 `VERSION` 是唯一版本源。普通任务不修改 `VERSION` 和 `CHANGELOG.md`。

只有负责人明确提出准备发布时，才汇总变化、建议 MAJOR/MINOR/PATCH、等待人确认，然后更新版本、Change Log 并创建本地发布 Commit。Tag、Push、Release 和部署仍需分别批准。

