# 工程规范与 Git 协作资料包

本目录把原来的“Git 与 GitHub 团队协作操作手册”和“工程规范模板”重新整理成两套相互配合的内容：

## A-工程规范与Git协作手册

给人阅读和查询：

- 先读这里：用一页记住 Commit、分支、CHANGELOG、版本和 ADR 的关系；
- 日常工作流速查：马上要拉取、建分支、提交、推送、合并或解决冲突时使用；
- Handbook：查看完整规则、权限边界、异常处理、发布和恢复；
- 专题参考：按需深入一个主题；
- 项目规范模板：复制到具体工程，作为项目内的规则和模板。

入口：[A-工程规范与Git协作手册/00-先读这里.md](A-工程规范与Git协作手册/00-先读这里.md)

## B-Agent-Git协作Skill

给 Codex/Agent 自动使用：

- Skill 名称：`git-team-workflow`；
- 默认允许自动发现，也支持显式调用 `$git-team-workflow`；
- 会先读取项目规则和 Git 状态；
- 不自动扩大 Commit、Push、PR、合并、部署或破坏性操作的权限；
- 详细步骤按需读取 `references/`。

入口：[B-Agent-Git协作Skill/.agents/skills/git-team-workflow/SKILL.md](B-Agent-Git协作Skill/.agents/skills/git-team-workflow/SKILL.md)

复制方法：[将 Skill 复制到项目](B-Agent-Git协作Skill/复制到项目.md)

## 文件边界

- 原目录 Git与GitHub团队协作文档包 和 工程规范模板 保留不变；
- 新输出只保存重写后的版本，不复制 docs/superpowers/plans 或 docs/superpowers/specs；
- 输出中的规则已经统一：普通开发不使用 [Unreleased]，合并分支不自动升级版本，Squash 是普通 PR 的默认合并方式；
- 项目复制模板中的项目约定区域需要由具体项目初始化时填写。
