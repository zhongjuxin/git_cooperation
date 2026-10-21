# 写入报告与审计提醒

## 报告格式

任务结束时，在给使用者的最终答复中输出下列报告。报告只列事实与待办事项，不复述任务过程。`git diff` 由使用者自行运行，报告不粘贴差异内容。

```markdown
## 项目知识

### 使用的已有知识

- `<文档路径>:<行号>`：<采用的结论>；<适用于本任务的理由>

### 写入的文件

- `<文件路径>`
  - 类型：<kind>
  - 动作：<新建 | 更新 | 替代>
  - 摘要：<一句话说明这份知识的内容>
  - 更新或替代的旧文件：<旧文件路径与 id；没有时填写「无」>
  - 验证依据：<verification.state 与证据；没有时填写「未验证」>

### 最近记忆修改

<实际写入知识时列出 docs/reports/memory-updates.md 与本次更新的条目；没有写入时填写「本次没有更新」>

### 未验证内容

- <结论>：<尚未验证的原因>

### 需要负责人确认

- <事项>：<需要确认的内容，例如 rule 或 decision 草稿、替代旧文件、文档与代码冲突>

### 检索范围

- 入口文件：<已读取的文件；缺失的文件>
- 检索目录与关键词：<目录>，<关键词>，<结果：有命中 | 没有匹配 | 目录不存在 | 被忽略规则排除 | 工具执行失败>

### 审计提醒

<满足条件时填写提醒内容；不满足时填写「未到审计条件」，并写明距离上次审计的天数与新增知识数量。>
```

没有写入知识文件时，「写入的文件」部分填写：`本次没有写入知识文件：<不满足反事实判断的理由>`。

只更新了 `docs/status/current.md` 时，在「写入的文件」中列出该文件，动作为「更新」。最近记忆修改入口的填写方式见 `references/recent.md`。

## 审计提醒计算

审计记录文件为 `docs/status/audit.md`，frontmatter 字段如下：

```yaml
---
last_completed_at: 2026-10-15
last_completed_commit: <审计时核对的提交哈希>
documents_at_last_audit: 23
next_due_at: 2026-10-29
last_report: docs/reports/audit-report.md
---
```

知识文件的统计范围：`docs/rules/`、`docs/requirements/`、`docs/adr/`、`docs/lessons/`、`docs/howto/`、`docs/maps/`、`docs/experiments/` 下的 `.md` 文件，不包含各目录中的 `README.md`。`docs/status/` 与 `docs/handoffs/` 不计入。

### 时间条件

当前日期大于或等于 `next_due_at` 时满足。

### 数量条件

自 `last_completed_commit` 以来新增的知识文件达到十份时满足。新增文件包括已经提交的与尚未提交的：

```text
git diff --name-only --diff-filter=A <last_completed_commit> HEAD -- docs/rules docs/requirements docs/adr docs/lessons docs/howto docs/maps docs/experiments
git status --short --untracked-files=all -- docs/rules docs/requirements docs/adr docs/lessons docs/howto docs/maps docs/experiments
```

第一条命令列出已经提交的新增文件。第二条命令中以 `??` 或 `A` 开头的行是尚未提交的新增文件。两份结果合并去除重复后计数；`last_report` 指向的审计报告中「审计新建的文件」列出的文件不计入。

### 特殊情况

| 情况 | 处理方式 |
| --- | --- |
| `docs/status/audit.md` 不存在，而且没有知识文件 | 不提醒 |
| `docs/status/audit.md` 不存在，已有知识文件 | 记录为首次审计，时间条件暂不计算；数量条件取当前知识目录内的知识文件数量，达到十份时提醒负责人；报告写明没有上一份审计基线 |
| `last_completed_commit` 无法解析，例如历史被改写；`git cat-file -e "<last_completed_commit>^{commit}"` 返回非零退出码（双引号在 PowerShell 中必须保留），或者 `git diff` 输出 `fatal: bad revision` | 数量条件无法计算，报告写明原因；只使用时间条件，并提醒负责人在下次审计时重新记录 |

### 提醒内容

任一条件满足时，在报告的「审计提醒」部分写明：满足的条件、距离上次审计的天数、新增知识数量，以及「负责人可以启动 `project-memory-refresh` 执行全库审计」。Agent 不自行启动审计。
