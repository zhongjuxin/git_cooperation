# 工程规范与 Git 协作资料包

本目录包含四部分内容：给人阅读的手册、可直接复制进工程的项目规范模板、给 Agent 使用的 Skills，以及重写之前的原始文档包。

## 工程规范与Git协作手册

给人阅读和查询：

- 先读这里：用一页记住 Commit、分支、CHANGELOG、版本和 ADR 的关系；
- 日常工作流速查：马上要拉取、建分支、提交、推送、合并或解决冲突时使用；
- Handbook：查看完整规则、权限边界、异常处理、发布和恢复；
- 专题参考：按需深入一个主题；
- 项目规范模板：复制到具体工程，作为项目内的规则和模板，包含 `AGENTS.md`、`PROJECT_RULES.md`、`CONTRIBUTING.md`、`CHANGELOG.md`、`docs/engineering/GIT_WORKFLOW.md`、`.gitignore` 与文档模板。

入口：[工程规范与Git协作手册/00-先读这里.md](工程规范与Git协作手册/00-先读这里.md)

## SKILLS

给 Codex/Agent 自动使用，按工程规模与用途选择：

| 目录 | Skill 名称 | 适用工程 |
| --- | --- | --- |
| `项目记忆Skills/` | `project-memory`、`project-memory-handoff`、`project-memory-refresh` | 需要把工程知识沉淀进仓库、按需检索与交接的工程 |
| `中小工程Git工作流Skills/` | `git-small-project-workflow` | 维护者较少、代码规模中小的仓库；不引入 `develop` |
| `团队协作Skills/` | `git-team-workflow` | 多人长期协作、需要 PR 审核门槛的仓库；`main + develop + 短期分支` |

两个 Git 工作流 Skill 的 Commit 授权与分支模型规则不同，同一个工程只放一个。

入口：

- 项目记忆三件套：[SKILLS/项目记忆Skills/README.md](SKILLS/项目记忆Skills/README.md)
- 中小工程 Git 工作流：[SKILLS/中小工程Git工作流Skills/git-small-project-workflow/SKILL.md](SKILLS/中小工程Git工作流Skills/git-small-project-workflow/SKILL.md)；复制方法见 [复制到项目.md](SKILLS/中小工程Git工作流Skills/复制到项目.md)
- 团队协作 Git 工作流：[SKILLS/团队协作Skills/git-team-workflow/SKILL.md](SKILLS/团队协作Skills/git-team-workflow/SKILL.md)

## Git与GitHub团队协作文档包

重写之前的原始文档，保留原样供查询与追溯。

## 文件边界

- 输出中的规则已经统一：普通任务保持 `VERSION`，合并一个分支不自动升级版本；`git-small-project-workflow` 在每次收尾维护 CHANGELOG 的“开发中”区域，`git-team-workflow` 只在发布时新增面向使用者的版本章节；Squash 依据仓库规则与明确授权执行；
- `项目记忆Skills/` 的说明材料（`README.md`、`README-8-types.md`、`acceptance-cases.md`、`AGENTS.snippet.md`）随 Skill 一起保存；复制进工程时只取三个 Skill 目录，并把 `AGENTS.snippet.md` 的内容合并进工程根目录的 `AGENTS.md`；
- 项目复制模板中的项目约定区域需要由具体项目初始化时填写。
