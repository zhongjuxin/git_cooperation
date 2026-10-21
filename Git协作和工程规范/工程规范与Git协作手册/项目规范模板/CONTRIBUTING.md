# 贡献指南

开始修改前阅读 [Project Rules](PROJECT_RULES.md)。需要异常处理、发布和恢复规则时阅读 [Git Workflow](docs/engineering/GIT_WORKFLOW.md)。

## 开始任务

首次接入（SSH、Git 身份、环境初始化）的完整说明见团队手册；开始修改前在本机先做身份与环境检查：

```bash
git status --short
git branch --show-current
```

- 确认工作区内容归属；
- 确认目标、范围、验收方式；
- 从项目约定指定的基线创建短期分支；
- 不用 Stash、Reset、Clean 或删除未知内容来“清理现场”。

普通双主线项目：

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feat/<short-topic>
```

## 修改和检查

- 只处理当前目标；
- 遵循现有目录、命名和工具链；
- 同步更新受影响的文档；
- 不提交秘密、日志、缓存、构建产物和无关大文件；
- 运行 Project Rules 中列出的项目命令；
- 至少执行 git diff --check；
- 区分离线检查与目标环境验证。

## Commit

```text
<type>(<scope>): <中文简述>
```

示例：

```text
feat(right-arm): 增加旋钮拍照动作
fix(workpoint): 修复claim超时后底盘提前离开
docs(git): 补充squash合并说明
```

一个 Commit 对应一个逻辑目的。代码、对应测试、必要配置和文档可以一起；独立功能、修复和重构要拆开。暂存后必须检查：

```bash
git diff --cached
```

Agent 只有在用户明确要求时创建本地 Commit。

## Pull Request

获得远端写操作授权后 Push 个人分支并创建 PR。PR 必须说明：

- 背景和目标；
- 实际修改；
- 明确未修改；
- 风险、兼容性和影响范围；
- 测试命令与结果；
- 文档和 ADR；
- 回滚方式；
- AI 辅助和人工检查范围。

普通短期分支默认通过 Squash and merge 合入 develop。至少一名非作者审核，保护分支的 Required Checks 必须通过。

## 版本和发布

普通任务不修改版本和 CHANGELOG。本项目不设置 [Unreleased]。只有确定正式发布时，才根据发布范围判断 MAJOR.MINOR.PATCH、新增 CHANGELOG 版本章节并创建发布 PR。

Tag、Release、合并和部署需要分别授权。

## 完成报告

至少列出：

- Commit SHA（如果已提交）；
- 修改摘要；
- 实际执行的检查及结果；
- 既有失败及证据；
- 文档变化；
- 已知问题和未完成验证；
- 下一步需要的授权。
