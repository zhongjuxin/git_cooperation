# 仓库原生项目记忆

## 目标与边界

项目知识以 Markdown 文件保存在工程仓库的 `docs/` 中，Git 记录每份知识的创建者、时间、修改过程与替代关系。三个 Skill 规定开发 Agent 在什么时候读取知识、怎样检索、什么时候写回、怎样维护与交接。

要实现的五件事：

1. Agent 开始任务时找到工程地图、当前状态与相关历史知识。
2. Agent 遇到困难时先检索已有文档，再开展新的调查。
3. Agent 作出决定、解决问题、得到实验结论后，把可以复用的内容写回仓库。
4. Git 记录知识的创建者、时间、修改过程与替代关系。
5. 人通过最近记忆修改入口快速发现新增和更新的知识。

范围之外的内容：云端汇总服务、后台采集程序、跨工程数据库、向量检索服务、宿主专用插件与 Hook。Skill 不执行提交与推送，不收集完整聊天记录、凭据与私人目录内容。

## 交付文件与安装位置

| 交付文件 | 放入工程后的位置 |
| --- | --- |
| `project-memory/` | `.agents/skills/project-memory/` |
| `project-memory-refresh/` | `.agents/skills/project-memory-refresh/` |
| `project-memory-handoff/` | `.agents/skills/project-memory-handoff/` |
| `AGENTS.snippet.md` | 内容合并进工程根目录的 `AGENTS.md`，原有规则保持原样 |
| `README.md`、`README-8-types.md`、`acceptance-cases.md` | 团队说明材料，保留在来源包；工程只安装 Skill、自动调用配置和验收用例 |

检索示例使用 `rg`。建议每位成员安装：Windows 使用 `winget install BurntSushi.ripgrep.MSVC`，macOS 使用 `brew install ripgrep`。

## 三个 Skill 的关系

```mermaid
flowchart TD
  A[开始任务] --> B[project-memory 读取]
  B --> C[开发与排障]
  C --> D[project-memory 写回]
  D --> E{满足审计条件}
  E -- 是 --> F[提醒负责人]
  F --> G[project-memory-refresh 审计]
  C --> H{需要更换会话}
  H -- 是 --> I[project-memory-handoff 创建]
  I --> J[新会话恢复]
  J --> B
```

| Skill | 调用时机 | 产出 |
| --- | --- | --- |
| `project-memory` | 新模块、新功能、重构、编译或运行错误、测试失败；开始、接手及任务结束；修改接口、依赖或操作流程；建立入口或迁移已有文档 | 有依据的知识读取、知识写入、最近记忆修改入口与写入报告 |
| `project-memory-refresh` | 负责人明确启动全库或指定范围审计 | 每份知识的处理结果、审计报告；全库审计更新审计记录 |
| `project-memory-handoff` | 更换会话、更换 Agent、暂停任务、恢复任务 | `docs/handoffs/` 中的交接文件；恢复时的当前理解与建议方向 |

## 八类知识

| kind | 目录 | 回答的问题 | 示例 |
| --- | --- | --- | --- |
| `rule` | `docs/rules/` | 必须遵守什么约束 | Release 版本只支持 64 位 Windows 10 及以上 |
| `requirement` | `docs/requirements/` | 要做什么，怎样算完成 | 离线标定功能的验收条件 |
| `decision` | `docs/adr/` | 为什么选择这个方案，什么时候重新考虑 | 标定结果使用 SQLite 单机保存 |
| `lesson` | `docs/lessons/` | 遇到什么问题，原因是什么，怎样处理，怎样验证 | Qt Release 版本启动时报缺少 DLL |
| `procedure` | `docs/howto/` | 怎样执行一项重复操作 | Windows Release 构建步骤 |
| `map` | `docs/maps/` | 代码从哪里进入，模块之间怎样连接 | 计费模块入口与数据流 |
| `experiment` | `docs/experiments/` | 在什么条件下试过什么，结果如何 | 电机 PID 参数范围测试 |
| `status` | `docs/status/current.md` | 现在完成了什么，哪里受阻，下一步做什么 | 当前阶段与进行中的事项 |

每类知识的作用、写入时机、正文结构、正例、常见误用见 `README-8-types.md`。字段与命名规则以 `project-memory/references/write.md` 为准，模板见 `project-memory/references/templates.md`。

## 检索与来源

| 手段 | 作用 |
| --- | --- |
| `map` | 提供模块职责、入口文件与检索关键词，帮助 Agent 缩小检索范围 |
| 关键词检索 | 使用报错原文、错误码、符号名、模块名在 `docs/` 中找到相关知识文件 |
| 来源核对 | 采用知识前核对症状、适用范围、生命周期、验证证据与替代关系；涉及代码行为的结论读取当前代码确认 |
| Git 历史 | `git log --follow` 与 `git blame` 提供作者、时间、修改过程；frontmatter 不重复记录这些信息 |

`map` 只提供入口与链接，具体结论在对应的知识文件中维护。知识文件说明当时的结论与依据，当前代码说明当前实现；两者不一致时由 Agent 判断原因并报告。

## 当前状态、正式知识与交接文件

| 文件 | 内容 | 维护方式 |
| --- | --- | --- |
| `docs/status/current.md` | 整个工程的当前阶段、进行中、阻塞、风险、下一步 | 持续更新；任务进行中只更新这个文件；历史由 Git 提供 |
| `docs/reports/memory-updates.md` | 最近一百条经过核对的知识新增、更新或替代摘要及原文件链接 | 知识文件实际变化后更新；人阅读近期修改时从此进入 |
| 七个知识目录中的文件 | 经过判断值得长期保留的规则、需求、决定、教训、步骤、地图、实验 | 结论确定后写入；同一主题只维护一份 |
| `docs/handoffs/<英文短名>.md` | 某一次任务的交接快照 | 创建后不再修改；同一任务再次交接时新建文件 |

`docs/status/audit.md` 保存全库审计记录，不属于知识文件。`docs/reports/audit-report.md` 保存最近一次全库审计报告，`docs/reports/audit-report-partial.md` 保存最近一次指定范围审计报告。近期修改入口也不属于知识文件，不增加第九种类型；详细结论由原知识文件负责。

## 结构校验与 HTML 看板

实际修改知识后运行 `py -3 .agents/skills/project-memory/scripts/verify_memory.py .`（macOS / Linux 使用 `python3`），检查必填字段、生命周期、验证状态、关联、来源路径与近期索引。脚本只使用 Python 3.10+ 标准库，不要求宿主工程执行 `npm init`、`pip install` 或调整构建配置。

HTML 看板直接从现有 Markdown 与 frontmatter 生成，不维护第二份索引，不读取交接正文。本地目录模式只读同步；离线模式把数据嵌入单个 HTML，`--metadata-only` 可去掉正文、证据与近期摘要。生成或刷新看板不修改知识与近期修改入口。命令和敏感性边界见 `project-memory/references/verification.md`。

## 生命周期与验证状态

| 字段 | 表达的内容 | 取值 |
| --- | --- | --- |
| `lifecycle` | 这份文档能否作为当前依据 | `draft`、`active`、`verified`、`superseded`、`archived` |
| `verification.state` | 某一次具体执行的结果 | `unverified`、`passed`、`failed`、`not-applicable` |

`draft`、`active`、`verified` 由编写者填写；`superseded` 在替代旧文档时写入，`archived` 在全库审计中写入。`lesson`、`procedure`、`experiment`、`map` 由编写者在满足验证条件后标记 `verified`；`rule`、`decision`、`requirement` 需要负责人确认。验证条件见 `project-memory/references/write.md`。

## 新工程建立方式

1. 把三个 Skill 目录复制到工程的 `.agents/skills/`；`project-memory/agents/openai.yaml` 开启宿主支持的隐式调用，`project-memory/evals/evals.json` 和 `project-memory-refresh/evals/evals.json` 提供行为测试提示词。
2. 把 `AGENTS.snippet.md` 的内容合并进工程的 `AGENTS.md`。
3. 要求 Agent 为工程建立项目知识入口。Agent 按照 `project-memory/references/migrate.md` 创建 `docs/README.md`、`docs/CONTEXT.md`、`docs/status/current.md` 与 `docs/reports/memory-updates.md`，在文档入口加入最近修改链接；内容无法确定的位置标记「待负责人补充」。
4. 负责人补充标记的内容，按照工程的 Git 流程提交。

知识目录在写入第一份对应文件时创建。

## 已有工程迁移

迁移一次完成，由 Agent 执行，负责人审查变化。

1. 完成「新工程建立方式」的第 1、2 步。
2. 要求 Agent 迁移已有文档。Agent 按照 `project-memory/references/migrate.md`：
   - 清点 `docs/`、`.workflow/memory` 与根目录中的 Markdown 文档，根据内容判断类型。
   - 建立映射表：原路径、新路径、类型、`id`、处理方式、依据。
   - 建立或改写入口文件，把映射表写入 `docs/README.md` 的「迁移记录」。
   - 使用 `git mv` 移动文档，补充 frontmatter，修改仓库内 Markdown 中指向旧路径的链接。旧路径不保留指向文件。
   - 无法确认类型或有效性的文档保留在原位置，列入待确认清单。
   - 输出完整清单。
3. 负责人运行 `git diff` 审查变化，回答待确认问题，确认已批准的规则与决定，然后按照工程的 Git 流程提交。

## 审计提醒的计算

`project-memory` 在每次任务结束时读取 `docs/status/audit.md`：

- 时间条件：当前日期大于或等于 `next_due_at`。`next_due_at` 等于上次审计日期加十四天。
- 数量条件：自 `last_completed_commit` 以来新增的知识文件达到十份，包括已经提交与尚未提交的新文件，不包括审计自身新建的继任文档。

任一条件满足时，Agent 在报告中提醒负责人。审计由负责人明确启动。计算命令与特殊情况见 `project-memory/references/report.md`。

## Agent 的行为与停止条件

| 阶段 | 行为 | 停止或报告的条件 |
| --- | --- | --- |
| 读取 | 读取五个入口文件，按任务关键词检索历史知识 | 没有命中时说明检索范围后继续调查 |
| 写回 | 分流机械与实质改动，同步失真文档，对候选新知识执行反事实判断 | 全部写入完成后一次报告，不在每份之间等待 |
| 报告 | 列出使用的旧知识、写入的文件、未验证内容、需要负责人确认的事项、审计提醒 | 任务结束时输出 |
| 审计 | 逐份核对，执行权限范围内的修改 | 报告分开列出已执行修改与建议动作 |
| 交接恢复 | 列出候选，读取所选文件，核对当前状态 | 列出候选后停止；输出当前理解后停止，使用者确认后才开始工程动作 |

## 负责人审查范围

- Agent 写成 `draft` 的 `rule`、`decision`、`requirement`：确认后改为 `verified`。
- 替代旧文件的改动：新文件的 `supersedes` 与旧文件的 `superseded` 标记。
- Agent 生成的 `id`：需要时修改。
- 文档与代码冲突、可能的实现缺陷。
- 审计报告中的建议动作，尤其是全部 `Delete` 与 `Replace`。
- 迁移清单中的待确认文档。
- 每次提交前的 `git diff`：确认没有私密信息，没有覆盖他人改动。

## 已知限制

- Skill 规定流程，无法保证每次都被 Agent 执行。各宿主是否加载 `AGENTS.md`、是否发现 `.agents/skills/` 中的 Skill、是否支持 `agents/openai.yaml`、任务中是否确实读取与写回，需要分别验证，验证方法见 `acceptance-cases.md`。
- 宿主没有自动加载入口时，无法捕获全部对话；只有 Agent 判断值得写回的结论进入仓库。
- 交接文件与知识文件在提交并推送之前只存在于当前工作区。
- 代码行为可以通过读取代码核实；运行环境、设备特性、操作经验等结论依赖编写者记录的证据。
- 审计提醒依赖 Agent 在任务结束时执行计算，不会自动定时触发。
