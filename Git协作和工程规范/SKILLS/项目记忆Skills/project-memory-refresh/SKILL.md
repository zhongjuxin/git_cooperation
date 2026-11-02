---
name: project-memory-refresh
description: >-
  负责人明确要求全库或指定范围审计项目知识时使用：检查 docs 中过期、重复、
  相互矛盾或替代关系错误的文件，也处理 project-memory 提醒后负责人启动的审计。
  逐份核对代码与测试，给出 Keep、Update、Consolidate、Replace、Delete 结果；
  写入审计报告，全库审计更新全库审计记录，实际修改知识时更新最近记忆修改入口。
---

# 项目知识全库审计 project-memory-refresh

## 结果与完成条件

结果：确认每份项目知识仍然准确、可以检索、与其他文档的关系清楚；写出审计报告并更新审计记录。

使用者：工程负责人、后续检索这些知识的 Agent 与开发人员。

完成条件：审计范围内每份文档都有一个处理结果；每项修改都有当前代码、测试或文档作为依据；每项建议动作都标明是否需要负责人确认；报告分开列出已经执行的修改与建议动作；全库审计写入 `docs/reports/audit-report.md` 与 `docs/status/audit.md`，指定范围审计写入 `docs/reports/audit-report-partial.md` 并保持全库记录与报告原样；实际修改知识时更新 `docs/reports/memory-updates.md`；结构校验已经运行，或报告写明无法运行的原因；产品代码、`AGENTS.md`、Skill 文件没有被修改。

## 启动方式

审计只在负责人或使用者明确要求时执行。`project-memory` 在任务结束时计算提醒条件，提醒条件满足不等于启动审计。

触发条件：

- 距离上次完成审计达到两周。
- 自上次审计以来新增项目知识达到十份。
- 使用者明确要求检查过期知识、重复知识、替代关系或文档质量。

使用者指定目录、模块或关键词时，只审计该范围。只审计部分范围时，`docs/status/audit.md` 的时间与数量记录保持原样，报告中写明审计范围。

## 审计范围

全库审计的候选文档：

- `docs/rules/`、`docs/requirements/`、`docs/adr/`、`docs/lessons/`、`docs/howto/`、`docs/maps/`、`docs/experiments/` 下的全部 `.md` 文件，不包含各目录中的 `README.md`。
- `docs/status/current.md`。

检查深度：

- `draft` 与 `active` 文档全部逐份检查。
- `verified` 文档检查关联代码、测试、版本与失效条件。自文档最后一次修改以来关联代码没有变化时，记录为「关联代码未变化」并给出 `Keep`。
- `superseded` 与 `archived` 文档只检查替代链接与归档原因是否有效。

## 流程

每一步开始时读取该步骤指定的 reference。

1. **确认基线。** 记录当前分支与 `git rev-parse HEAD`，作为本次审计核对的提交。读取 `docs/status/audit.md` 与上一份审计报告；没有全库审计记录时，在报告中写明「首次审计，没有上一份审计基线」，时间条件暂不计算，数量条件从当前知识文件数量统计。
2. **逐份调查。** 读取 `references/investigate.md`。逐份核对文档与当前代码、测试、其他文档；再从整体检查重复、矛盾与替代关系。
3. **判定处理结果。** 读取 `references/classify.md`。每份文档给出 `Keep`、`Update`、`Consolidate`、`Replace`、`Delete` 中的一个结果，并确定由 Agent 直接执行还是交负责人确认。
4. **执行可以直接执行的动作。** 按照 `references/classify.md` 的执行权限表处理；需要负责人确认的动作只写入报告。
5. **写出报告并维护入口。** 读取 `references/report.md`。按照审计范围写入全库报告或指定范围报告，同时输出给使用者；全库审计更新 `docs/status/audit.md`。实际修改知识文件时依照 `project-memory/references/recent.md` 更新最近记忆修改入口。
6. **校验结构。** 实际修改知识、审计记录或近期入口后，读取 `project-memory/references/verification.md` 并运行 Python 标准库校验；没有 Python 3.10+ 时在报告中写明未运行原因。

## 边界

- 不修改产品代码、测试代码、构建脚本。
- 不修改 `AGENTS.md`、Skill 文件、流程说明文件。
- 知识文件描述的规则或需求与代码不一致时，知识文件与代码都保持原样，在报告中列为可能的实现缺陷，由负责人决定。
- 删除准确但价值不足的文档需要负责人确认。
- 不建立归档目录。被替代与被归档的文档留在原位置，版本历史由 Git 提供。
- 本 Skill 不执行 `git add`、`git commit`、`git push`。审计修改由负责人审查后按照工程的 Git 流程提交。
