# ADR 使用说明

ADR（Architecture Decision Record，架构决策记录）用于说明“为什么做出一个长期技术选择”。它不替代 Commit、代码注释、CHANGELOG 或普通开发日志。

开始前阅读 [Project Rules](../../PROJECT_RULES.md) 和 [Git Workflow](../engineering/GIT_WORKFLOW.md)。

## 什么时候建议 ADR

- 改变模块职责或边界；
- 改变公共接口、协议、配置结构或数据格式；
- 改变进程、网络、线程、数据流、控制权或资源生命周期；
- 引入、替换或移除关键依赖、框架、数据库或基础设施；
- 形成后续开发必须遵守的长期约束；
- 在多个可行方案中做出有明显取舍的选择；
- 新方案替代旧方案，需要保留“为什么换”。

通常不需要 ADR：

- 普通 Bug；
- 局部参数或位姿调整；
- 日志或文案；
- 常规测试；
- 不改变外部行为的简单整理；
- 明显可逆、无长期影响的维护。

Agent 发现重要决策时先提出背景、候选方案、取舍和影响；负责人确认后才创建正式 ADR。

## 编号、状态和命名

文件名：

```text
ADR-0001-short-decision-title.md
ADR-0002-another-decision.md
```

编号递增，不复用历史编号。状态：

- Proposed：已提出，未确认；
- Accepted：已确认并执行；
- Superseded：已被新的 ADR 替代；
- Deprecated：不再推荐，但没有直接替代；
- Rejected：讨论后未采用。

旧 ADR 不直接删除；被替代时保留原文并链接到新 ADR。

## 模板

```markdown
# ADR-0001：决策标题

## Status
Proposed / Accepted / Superseded / Deprecated / Rejected

## Date
YYYY-MM-DD

## Context
问题、约束、已有行为和决策原因。

## Decision
选择了什么，适用范围是什么。

## Alternatives
考虑过的方案和未采用原因。

## Consequences
收益、代价、风险和维护影响。

## Validation
验证方法、结果和重新评估条件。

## References
Issue、PR、Commit、文档或实验记录。
```

Accepted 只表示决策被确认，不等于真机或生产验证已经成功。

## 提交方式

ADR 与实现不可分割时，可以和代码、测试一起放在原子 Commit；如果 ADR 先于实现确认，也可以单独提交：

```text
docs(adr): 记录<决策主题>
```
