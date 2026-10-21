# 审计报告与审计记录

## 报告位置

全库审计报告写入 `docs/reports/audit-report.md`；指定范围审计报告写入 `docs/reports/audit-report-partial.md`，保持全库报告原样。分别覆盖同类范围最近一份报告，历次报告由 Git 历史保存；写入后把同样的内容输出给使用者。

## 报告格式

```markdown
# 项目知识审计报告

## 审计信息

- 审计日期：<YYYY-MM-DD>
- 核对的提交：<git rev-parse HEAD 的输出>
- 分支：<分支名>
- 审计范围：<全库 | 指定的目录、模块或关键词>
- 上次全库审计：<日期与提交；没有记录时填写「首次审计，没有上一份审计基线」>
- 全库审计基线：<全库审计填写「本次更新」；指定范围审计填写「本次未改变全库审计基线」>

## 数量

| 结果 | 数量 |
| --- | --- |
| 检查的文档 | <N> |
| Keep | <N> |
| Update | <N> |
| Consolidate | <N> |
| Replace | <N> |
| Delete | <N> |

## 已经执行的修改

- `<文件路径>`（<id>）
  - 结果：<Update | Consolidate | Replace | Delete；只记录已获授权并执行的动作>
  - 证据：<代码位置、测试结果、提交>
  - 修改内容：<修改了什么>
  - 合并信息：<Consolidate 时写明权威文档、合并进来的内容、被标记 superseded 的文档；其他情况填「无」>

## 需要负责人确认的建议动作

- `<文件路径>`（<id>）
  - 建议结果：<Replace | Delete | Consolidate | Update>
  - 证据：<代码位置、测试结果、提交>
  - 建议动作：<具体动作>
  - 已经准备的内容：<Replace 时填写继任文档路径；没有时填写「无」>

## 可能的实现缺陷

- `<知识文件路径>`：<规则、需求或决定的内容> 与 `<代码路径:行号>` 的行为不一致

## 验证缺口

- `<文件路径>`：<无法核实的结论>；<无法核实的原因>

## 审计新建的文件

- `<文件路径>`：<继任文档对应的旧文档 id>

## 未修改的文档

- `<文件路径>`（<id>）：<Keep 的理由，例如「关联代码未变化」>

## 最近记忆修改

<实际修改知识时列出 docs/reports/memory-updates.md 与已更新的条目；未修改时填写「本次没有更新」>
```

没有内容的部分填写「无」，不删除标题。

## 更新审计记录

审计范围为全库时，报告写入后更新 `docs/status/audit.md`。文件不存在时创建：

```markdown
---
last_completed_at: <审计日期 YYYY-MM-DD>
last_completed_commit: <核对的提交哈希>
documents_at_last_audit: <审计修改完成后的知识文件数量>
next_due_at: <审计日期加十四天 YYYY-MM-DD>
last_report: docs/reports/audit-report.md
---

# 全库审计记录

frontmatter 由 `project-memory-refresh` 在全库审计完成后更新；`project-memory` 读取这些字段计算审计提醒条件。历次记录由 Git 历史提供。
```

字段说明：

| 字段 | 含义 |
| --- | --- |
| `last_completed_at` | 最近一次全库审计完成的日期 |
| `last_completed_commit` | 该次审计核对的提交，也是计算新增知识数量的起点 |
| `documents_at_last_audit` | 该次审计修改完成后的知识文件数量，统计范围与 `project-memory` 的 `references/report.md` 相同 |
| `next_due_at` | `last_completed_at` 加十四天 |
| `last_report` | 最近一次审计报告的路径 |

只审计部分范围时保持本文件原样；报告明确写入审计范围与「本次未改变全库审计基线」。

`last_completed_commit` 记录审计开始时的 `HEAD`。审计修改本身尚未提交，不能把尚未产生的提交写入本字段。
