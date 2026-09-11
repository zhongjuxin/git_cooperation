---
name: git-small-project-workflow
description: "为中小型代码仓库提供轻量 Git 协作、提交、验证和发布流程；适合维护者较少但可能连接真实设备的项目，不强制引入完整 GitFlow。只要用户提到提交、commit、暂存、分支、版本、VERSION、CHANGELOG、发版、发布、回退、回滚、Push、PR、合并，或者改完代码后问要不要提交、记不记 CHANGELOG、动不动 VERSION、怎么写 TODO，都先用本 Skill 选择分支、暂存、验证和提交方式；涉及设备与部署操作时按风险等级加严验证。"
metadata:
  short-description: "中小工程的轻量 Git 与安全交付流程"
---

# 中小工程 Git 工作流

这套 Skill 适合维护者较少、代码规模中小、但修改可能影响现场设备或部署结果的项目。
原则是只在安全和交付边界上严格，不把小工程变成大型组织的审批系统。

## 何时使用

涉及代码、配置、启动入口、目录、分支、Commit、PR、版本、发布、部署、通信、
进程清理、超时、取消或设备安全行为时使用。

先区分请求类型：

- 解释、评审、方案和只读审计：只读检查，不创建分支、不写文件、不提交、不连接设备。
- 实施任务：按下面流程执行，但仍不能从“修改代码”推断 Push、Merge、Tag、Release 或部署权限。

仓库规则和用户最新指令优先。不要自动引入 `develop`、Release 分支、审批矩阵或新平台。

## 开工检查

先读取仓库的 `AGENTS.md`、`CONTRIBUTING.md`、`README` 和相关架构/部署文档，
再执行：

```text
git status --short
git branch --show-current
git remote -v
```

若有不属于本任务的修改、暂存内容或未跟踪文件：

- 不自动 stash、clean、restore、reset 或删除；
- 不把未知内容混入提交；
- 先报告路径、来源不明处和影响。

开工前写清：目标、非目标、基线、验证范围、真机/部署范围和远程写权限。

## 按风险选验证

| 风险 | 典型改动 | 最低验证 |
| --- | --- | --- |
| A 文档 | README、注释、说明 | 链接检查、`git diff --check` |
| B 普通代码 | 不改变协议和设备动作的逻辑 | 相关测试、项目已有静态检查 |
| C 配置/接口 | YAML、环境变量、CLI、消息格式、退出码 | Schema/契约测试、相关集成测试、文档同步 |
| D 设备/运行链 | 机械臂、夹爪、相机、Gateway、Supervisor、取消/恢复、部署 | 高风险路径离线检查；Linux/目标机检查和真机验收分开记录 |

“离线测试通过”不能写成“真机验证通过”；只报告实际运行过的命令和结果。

## 分支与 Commit

默认采用：

```text
main（稳定基线） → 一个短期任务分支 → 评审/验证 → main
```

短期分支使用 `feat/<topic>`、`fix/<topic>`、`refactor/<topic>`、
`test/<topic>`、`docs/<topic>`、`chore/<topic>`。若宿主工具要求前缀，
可用 `codex/fix/<topic>` 等形式。没有明确多人长期并行需求时不建 `develop`。

一个 Commit 只表达一个可独立说明、审核、验证和回退的逻辑目的。不可分割的实现、
测试、配置和必要文档可以同提交；不要按文件数量拆分。

推荐摘要：

```text
<type>(<scope>): <中文简述>
```

示例（输入→输出）：

```text
输入：新增一键构建脚本，并让 GUI 链接后自动带上运行时 DLL
输出：feat(build): 新增一键构建脚本并自动部署运行时DLL
```

提交前精确暂存并检查：

```text
git diff --cached
git diff --cached --check
```

只有用户明确要求时才创建本地 Commit。PR 至少说明背景、改动、未改边界、风险、
实际验证、未验证项、版本影响和回滚方式。普通任务分支可以 Squash；发布或需要保留
Commit 作为审计证据的分支不自动 Squash。

## 版本、文档与记录

普通开发、重构、补测试和调查：

- 不机械修改 `VERSION`；
- 不为每个 Commit 写 CHANGELOG；
- 不添加每日流水账式 `[Unreleased]`。

正式发布或部署时才按兼容性判断：

```text
PATCH：向后兼容的缺陷/安全修复
MINOR：向后兼容的新能力
MAJOR：配置、协议、数据、部署或用法不兼容
```

发布记录面向使用者，写行为变化、配置迁移、验证边界和回滚点，不复制全部 Commit。
版本源（例如 `VERSION` 与构建配置）必须一致。

ADR 只用于会长期约束多个模块、且存在明确取舍的决定；未经人工确认不新建。
Development Log 只记录代码无法还原但对交接有价值的现场调查和失败实验；不得写入
密码、Token 或完整 `.env`，也不代替 CHANGELOG。

## TODO 与债务交接

明知欠下、当场写下。仓库根目录只放一份 `TODO.md`，格式：

```text
- [ ] TODO-001 一句话（发布：2026-09-10，发布人：可选）验收：可验证的完成标准
```

规则：每条必须有验收标准，禁止无主 TODO；完成后删除该条，
并把结论并入 CHANGELOG 当前开发段（不单开流水账条目）。
TODO 条目本身不代替提交说明，关闭 TODO 的提交正文里写 `closes TODO-00X`。

## 远程、真机和破坏性操作

Push、PR、Merge、Tag、Release、部署和修改远端仓库分别需要当前任务的明确授权。
涉及设备时还要确认目标机器、Commit、配置哈希、回退点和人工接管方式。

未明确确认时，不执行会丢失历史或工作区内容的操作：

```text
git reset --hard
git clean -fd
git restore <未知修改>
git rebase <共享分支>
git push --force
删除分支/标签/remote，或删除/重建 .git
```

## 不做的过度治理

除非团队规模和发布节奏已经证明有必要，否则不引入完整 GitFlow、长期 `develop`、
每改一次升版本、每改一次写 CHANGELOG/ADR、每日 Development Log、复杂审批矩阵、
大型多平台 CI、自动发布系统或为格式统一而重写历史。

## 交接

最后用简短报告说明：改了什么、没改什么、运行了哪些检查、哪些仍需目标机验证、
如何回退，以及是否执行了远程或硬件操作。

每次改完代码收尾时主动问用户四件事，不要默认替用户决定：
记不记 CHANGELOG、VERSION 动不动、交不交 Commit、有没有要挂的 TODO。
