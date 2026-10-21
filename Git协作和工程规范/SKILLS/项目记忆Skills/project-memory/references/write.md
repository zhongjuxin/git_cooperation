# 判断写回与写入规则

## 六类信号

出现下列信号时检查是否写回。信号只表示需要检查，是否写入由反事实判断决定。

| 信号 | 示例 | 常见类型 |
| --- | --- | --- |
| 新增约束 | 确认 Release 版本不再支持 Windows 7 | `rule` |
| 解决重复问题 | 第二次遇到同一个链接错误并找到原因 | `lesson`、`procedure` |
| 改变设计决定 | 标定结果改用 SQLite 保存 | `decision` |
| 完成重要实验 | 测得电机 PID 参数的有效范围 | `experiment` |
| 完成阶段交接 | 模块开发阶段结束，入口与职责已经稳定 | `status`、`map` |
| 修改公开操作流程 | 构建脚本参数发生变化 | `procedure` |

重大变更的判定：修改接口、依赖、平台支持、数据格式属于重大变更，需要检查是否写入 `decision`；改名、调整格式、修改注释不属于重大变更。

## 反事实判断

> 如果这份知识文件被删除，后续人员只阅读最终代码、测试、注释与现有文档，是否仍然可能重复同一项调查、重复同一个错误，或者承担明显风险？

可能时写入。不可能时不写入，并在报告中写明理由。任务已经完成、投入时间长、改动行数多，都不能单独构成写入理由。

已有知识文件变得不准确时，即使没有新结论也需要更新该文件，因为保留错误内容会误导后续人员。

值得保留的内容：难以从代码中推断出来的原因、已经生效的处理方法、失败过的尝试及其失败原因、适用条件与不适用情形、选择理由与重审条件、实验条件与结果。

## 写入节奏

- 任务进行中：只更新 `docs/status/current.md` 中与本任务相关的部分。该文件不存在时按照 `templates.md` 的 status 模板创建。其他人负责的部分保持原样。
- `lesson`：处理方法已经在本次任务中生效之后写入。问题尚未解决时，写入 `current.md` 的阻塞部分。
- `rule`、`decision`、`requirement`：内容确定后写成 `draft`，等待负责人确认。
- 其他类型：内容确定之后写入。

## 逐份处理

```mermaid
flowchart TD
  A[列出候选知识] --> B[处理一份]
  B --> C{还有候选}
  C -- 有 --> B
  C -- 没有 --> D[一次报告]
```

每份候选按照下列顺序处理，完成一份之后再处理下一份：

1. 使用这份知识自身的关键词检索已有文档。多份候选不合并检索。
2. 按照命名表选择类型与目录。
3. 判断与已有文档的关系：

| 情形 | 处理方式 |
| --- | --- |
| 已有文档描述同一问题、同一原因、同一处理方法 | 更新已有文档，保持路径与 `id` |
| 同一模块，原因或处理方法不同 | 新建文档，双方 `related` 互相写入对方 `id` |
| 适用条件不同，而且可以同时成立 | 新建文档，双方 `related` 互相写入，正文写明各自的适用条件 |
| 新结论推翻旧结论 | 替代：新文档 `supersedes` 写入旧 `id`；旧文档 `lifecycle` 改为 `superseded`，正文标题下方写明指向新文档的链接；旧文件保留在原位置；报告列为需要负责人审查的事项 |

4. 按照「来源核对」一节核对来源。
5. 写入文件。
6. 已有 `map` 覆盖相关模块时，在该 `map` 的「相关知识」部分加入新文档链接。

多份候选一起起草时，检索结果会互相混杂，临时编号也会进入正文，因此逐份处理。正文不出现「第 3 条知识」这类起草时使用的编号。

## 唯一权威文件

- 同一事实只在一个文件中维护。其他文件使用链接引用，不复制正文。
- 需求写入 `requirement`，决定写入 `decision`，操作步骤写入 `procedure`，实验写入 `experiment`。
- 一个主题使用一个文件。多个主题不追加到同一个日志文件。

## 来源核对

- 涉及代码行为的结论，例如默认值、取值范围、状态含义、调用顺序，写入前读取当前代码中的定义位置，并在正文写明 `路径:行号`。
- 无法从当前代码核实的结论写明来源，例如「本次任务的排查结论」，不写成确定事实。
- `source_commits` 只填写已经存在、而且能够从主分支到达的提交，使用 `git merge-base --is-ancestor <提交哈希> <主分支名>` 检查，退出码为 0 表示可以到达。只存在于其他分支的提交，哈希可能在变基或压缩合并后改变，不写入 `source_commits`；在正文的来源或验证部分写明分支名或合并请求编号，并标注「待合并」。不预先填写尚未产生的提交。
- 验证证据记录实际执行的步骤、环境与结果位置。本地测试通过只记录为对应工作区的结果，不写成某个提交已经通过持续集成。

## frontmatter

最小结构，五个字段全部必填：

```yaml
---
id: LSN-qt-release-dll-missing
kind: lesson
scope: Windows / Qt / Release
lifecycle: active
verification:
  state: unverified
  evidence: []
---
```

| 字段 | 含义 |
| --- | --- |
| `id` | 仓库内稳定唯一的标识，大写前缀加文件名主体 |
| `kind` | 八类之一：`rule`、`requirement`、`decision`、`lesson`、`procedure`、`map`、`experiment`、`status` |
| `scope` | 平台、模块、版本、设备；不适用情形记录在正文「适用范围」部分 |
| `lifecycle` | 生命周期，取值见下表 |
| `verification.state` | 验证状态，取值见下表 |
| `verification.evidence` | 实际执行的步骤、环境、结果位置，每条一个字符串 |

条件字段，只在存在可靠依据时写入：

| 字段 | 含义 |
| --- | --- |
| `source_files` | 形成结论时参考的代码、文档、测试、配置文件，使用仓库相对路径 |
| `source_commits` | 已经存在并提供证据的提交 |
| `related` | 适用条件不同但相互关联的文档 `id` |
| `supersedes` | 被本文件替代的旧文档 `id` |

作者、创建时间、修改时间由 Git 提供，frontmatter 不重复记录。字符串中包含 `: ` 或 ` #` 时使用双引号包裹整个值。

## 生命周期与验证状态

`lifecycle` 取值：

| 取值 | 含义 | 写入方式 |
| --- | --- | --- |
| `draft` | 内容未完成或尚未确认，不能作为当前依据 | 手工填写 |
| `active` | 作为当前依据使用，尚未完成该类型要求的验证或确认 | 手工填写 |
| `verified` | 已经完成该类型要求的验证或确认 | 手工填写，条件见下表 |
| `superseded` | 已被新文档替代，正文标题下方指向新文档 | 替代动作写入 |
| `archived` | 适用对象已经不存在，仍需保留历史 | 全库审计写入 |

`verification.state` 取值：

| 取值 | 含义 |
| --- | --- |
| `unverified` | 尚未执行验证 |
| `passed` | 某次具体执行的结果与文档一致 |
| `failed` | 某次具体执行的结果与文档不一致 |
| `not-applicable` | 文档没有可以执行的验证，例如决定、需求、当前状态 |

两个字段含义不同，不能互相替代。`lifecycle: verified` 表示这份文档已经完成验证流程；`verification.state: passed` 表示某一次具体执行的结果。执行结果为 `failed` 时，`lifecycle` 改为 `draft`，修正内容后重新验证。

各类型标记 `verified` 的条件：

| kind | 条件 | 标记者 |
| --- | --- | --- |
| `lesson` | 按照文档重新执行，问题与处理结果都能复现且一致；有持续集成时链接对应结果；设备相关结论写明设备型号与固件或驱动版本 | 编写者 |
| `procedure` | 按照文档步骤完整执行一次，结果与「验证方法」一致；有持续集成时链接对应结果；设备相关步骤写明设备型号与版本 | 编写者 |
| `experiment` | 条件、参数、原始数据位置齐全，结论只覆盖实际测试过的范围 | 编写者 |
| `map` | 文中每个入口路径与符号在当前代码中存在 | 编写者 |
| `rule` | 负责人确认 | 负责人；负责人在当前任务中明确确认时由 Agent 标记 |
| `decision` | 负责人确认 | 同上 |
| `requirement` | 负责人确认 | 同上 |
| `status` | 不使用 `verified`，保持 `active`，`verification.state` 为 `not-applicable` | 无 |

处理方法生效一次但尚未复现验证的 `lesson`，填写为 `lifecycle: active`、`verification.state: passed`，证据写明那一次执行的环境与结果。

## 命名表

| kind | 前缀 | 目录 | 文件名示例 |
| --- | --- | --- | --- |
| `rule` | `RUL-` | `docs/rules/` | `rul-win-only-no-xp.md` |
| `requirement` | `REQ-` | `docs/requirements/` | `req-offline-calibration.md` |
| `decision` | `DEC-` | `docs/adr/` | `dec-use-sqlite-single-node.md` |
| `lesson` | `LSN-` | `docs/lessons/` | `lsn-qt-release-dll-missing.md` |
| `procedure` | `HOW-` | `docs/howto/` | `how-build-windows-release.md` |
| `map` | `MAP-` | `docs/maps/` | `map-billing-module-entry.md` |
| `experiment` | `EXP-` | `docs/experiments/` | `exp-motor-pid-range-test.md` |
| `status` | `STS-` | `docs/status/` | `current.md`，单文件快照 |

命名规则：

1. 文件名使用小写英文短名，只包含小写字母、数字与连字符，不包含中文、空格、日期。
2. `id` 由大写前缀加文件名主体组成。文件 `lsn-qt-release-dll-missing.md` 的 `id` 是 `LSN-qt-release-dll-missing`。
3. `status` 只有 `docs/status/current.md` 一份，`id` 为 `STS-current`，历史由 Git 提供。
4. `docs/status/audit.md` 是全库审计记录，不属于知识文件，没有 `kind` 字段。
5. 标题、正文、适用范围说明使用中文。代码标识符、文件名、命令名保留英文原名。
6. 新建文件前使用 `rg -n "^id: " docs` 确认 `id` 没有重复。
