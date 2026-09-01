# Project Rules

本文件是本项目对开发人员和 AI Agent 的协作入口。开始任务先读本文件；具体操作与异常处理见 [Git Workflow](docs/engineering/GIT_WORKFLOW.md)，贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 1. 规则优先级

1. 用户/项目负责人对当前任务的最新明确要求；
2. 本项目的项目约定和已接受 ADR；
3. 本文件的强制规则；
4. 通用默认做法。

上级指令不能授权泄露凭证、覆盖未知修改或擅自扩大外部操作范围。

## 2. 开始任务前

必须执行并检查：

```bash
git status --short
git branch --show-current
```

同时阅读与任务相关的 README、架构文档和 ADR。

如果工作区存在未提交、已暂存或未跟踪内容：

- 不自动 Stash、Reset、Clean、恢复、移动或删除；
- 不暂存、提交或覆盖不属于当前任务的修改；
- 先报告来源不明的内容；
- 只有负责人明确确认可以共存且范围不冲突时才继续。

## 3. 权限边界

Agent 可以在任务范围内：

- 读取代码和文档；
- 检查仓库状态、历史和差异；
- 修改明确属于任务的文件；
- 运行项目已有检查；
- 准备 Commit、PR、CHANGELOG 和 ADR 内容。

Agent 只有在用户明确要求时才创建本地 Commit。

以下操作需要针对当前目标的明确授权：

- 添加、修改或删除 Remote；
- Push 或创建/删除远端分支；
- 创建、更新或合并 Pull Request；
- 创建、移动或删除 Tag/Release；
- 部署到服务器、设备或生产环境；
- Reset Hard、Clean、Force Push、重写共享历史；
- 删除或重新初始化现有 .git。

一次授权不自动延续到以后任务。

## 4. 分支模型

<!-- PROJECT-BRANCH-MODEL:START -->

本项目分支模型：初始化时根据项目实际情况填写（`main + 短期分支`，或 `main + develop + 短期分支`）。

下面是双主线团队项目的默认规则。采用单主线时，初始化人员必须删除或改写其中所有 `develop`、Release PR 和双主线流程，不能保留与项目实际情况不一致的模板文字。

- main：稳定、可发布版本；
- develop：日常集成与验证；
- 普通任务从最新 develop 创建；
- 稳定版紧急修复从 main 创建 hotfix/*；
- 进入 main/develop 的修改通过 Pull Request；
- 普通功能和修复 PR 默认 Squash and merge；
- 发布 PR 不使用普通功能的 Squash 规则；
- 合并后删除短期分支。

<!-- PROJECT-BRANCH-MODEL:END -->

常用分支：

```text
feat/<short-topic>
fix/<short-topic>
refactor/<short-topic>
test/<short-topic>
docs/<short-topic>
chore/<short-topic>
hotfix/<version-or-issue>
```

主题使用小写英文和短横线，不用人名、tmp、test1 或“最终版”。

## 5. 一次任务的流程

1. 阅读规则，检查仓库状态；
2. 确认目标、明确不修改内容和验收方式；
3. 从正确基线创建短期分支；
4. 完成最小、聚焦的修改；
5. 同步更新受影响的文档；
6. 运行相关测试和项目已有检查；
7. 检查最终 Diff、秘密、日志、生成物和大文件；
8. 按逻辑目的规划 Commit；
9. 获得明确要求后创建本地 Commit；
10. 汇报 SHA、测试、既有失败、风险和遗留问题；
11. 等待远端或部署授权。

## 6. Commit

格式：

```text
<type>(<scope>): <中文简述>
```

常用 Type：feat、fix、refactor、test、docs、chore、build、ci、perf、revert。

一个 Commit 只表达一个可以独立说明、审核、验证和回退的逻辑目的。实现、对应测试、必要配置和文档可以在同一个 Commit；彼此独立的功能、修复和重构必须拆分。不按文件数量机械判断。

Git 作者使用实际负责人的姓名和邮箱，不使用 AI、公共机器人或虚假身份。

## 7. 检查和测试

所有任务至少：

```bash
git diff --check
git status
```

并检查任务范围、秘密、日志、构建产物、大文件和文档。按“项目约定”运行项目已有 lint、typecheck、test、build，不擅自引入新的工具链。

相关测试和新测试必须通过。全仓库有既有失败时，必须证明它在修改前存在、与本任务无关，并在报告中列出命令、失败项和证据。无法证明时停止。

软硬件或部署项目必须区分离线验证和目标环境验证；未经授权不操作真实设备或生产环境。

## 8. 文档

安装、启动、参数、配置、公共接口、消息格式、目录、模块职责、部署、回滚或用户可见行为变化时，在同一任务中更新相关文档。没有实际影响时不制造文档修改。

- README：项目入口和使用；
- 本文件：项目规则；
- CONTRIBUTING：贡献清单；
- Git Workflow：完整规则；
- CHANGELOG：正式版本变化；
- ADR：长期技术决策；
- Development Log：复杂调试和现场证据。

## 9. 版本和 CHANGELOG

普通 Commit、功能分支和 PR 不修改版本号，也不要求更新 CHANGELOG。本项目不使用 [Unreleased]。

只有确定准备正式发布时：

1. 汇总已合入的 PR、Commit、ADR 和验证结果；
2. 按兼容性建议 MAJOR.MINOR.PATCH；
3. 经负责人确认后更新版本源；
4. 在 CHANGELOG 新增对应版本章节；
5. 创建发布 Commit/PR；
6. Tag、Release 和部署分别获得授权。

合并一个分支不自动产生 Patch 版本。

## 10. ADR 与 Development Log

模块边界、公共接口、协议、数据流、进程模型、控制权、关键依赖或其他长期约束发生有取舍的变化时，先提出 ADR；负责人确认后再创建。普通 Bug、局部参数和常规测试不需要 ADR。

现场联调、难复现故障、外部环境、失败方案或验证缺口对交接有价值时，使用 Development Log；不记录普通日常流水账。

## 11. 项目约定

<!-- PROJECT-CONVENTIONS:START -->

- 项目名称：初始化时填写
- 项目类型：初始化时填写
- 分支模型：初始化时填写；单主线 / 双主线
- 稳定分支：`main`
- 集成分支：初始化时填写；单主线写“未启用”，双主线写 `develop`
- 版本号来源：采用本规范版本机制时使用根目录 `VERSION` 作为唯一来源；语言生态中的版本字段从它同步
- 未启用正式版本机制：删除模板 `VERSION`，并在此写“未启用”
- 测试命令：初始化时填写
- Lint/Typecheck/Build 命令：初始化时填写
- 是否需要部署或软硬件验证：初始化时填写
- 是否启用 Development Log：初始化时填写
- 项目特有权限与安全约束：初始化时填写
- 文档入口：初始化时填写

<!-- PROJECT-CONVENTIONS:END -->
