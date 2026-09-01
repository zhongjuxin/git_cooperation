# ADR 使用说明

ADR（Architecture Decision Record，架构决策记录）用于说明“为什么做出一个长期技术选择”。它不替代 Commit、代码注释或普通开发日志。

开始前阅读 [Project Rules](../../PROJECT_RULES.md) 和 [完整工程规范](../engineering/GIT_WORKFLOW.md#14-adr)。

## 1. 创建条件

以下变化通常应建议 ADR：

- 改变模块职责或边界；
- 改变公共接口、协议或配置结构；
- 改变进程、线程、网络或数据流模型；
- 改变权限、控制权或资源生命周期；
- 引入或替换重要依赖、框架、数据库或基础设施；
- 形成后续开发必须遵守的长期约束；
- 放弃已有方案并转向新的技术路线。

以下变化通常不需要 ADR：

- 普通 Bug 修复；
- 日志或文案调整；
- 局部参数修改；
- 常规测试；
- 不影响外部行为的简单整理；
- 明显、可逆、无长期影响的维护。

AI Agent 发现重要决策时应先提出建议，说明候选标题、背景、备选方案、影响和验证方式。只有人确认决策后，Agent 才创建正式 ADR。

## 2. 编号与命名

文件名：

```text
ADR-0001-short-decision-title.md
ADR-0002-another-decision.md
```

编号递增，不复用已删除或已废弃的编号。标题使用能够说明决策结果的短语。

## 3. 状态

- `Proposed`：提出，尚未确认；
- `Accepted`：已确认并执行；
- `Superseded`：已被新的 ADR 替代；
- `Deprecated`：不再推荐，但没有直接替代；
- `Rejected`：讨论后未采用。

被替代的 ADR 保留原文，并链接到新 ADR，不直接删除历史记录。

## 4. 模板

```markdown
# ADR-0001：决策标题

## Status

Accepted

## Date

YYYY-MM-DD

## Context

说明当前问题、约束、已有行为以及为什么需要决策。

## Decision

明确写出选择了什么，以及适用范围。

## Alternatives

### 方案一

说明方案及未采用原因。

### 方案二

说明方案及未采用原因。

## Consequences

### 正面影响

- 说明收益。

### 代价与风险

- 说明代价、限制和需要承担的维护工作。

## Validation

说明如何验证决策有效，以及什么情况需要重新评估。

## References

- 关联 Issue、PR、Commit、文档或实验记录。
```

## 5. 提交方式

ADR 与实现不可分割时，可以和相关代码、测试放在同一个原子 Commit；如果 ADR 本身先于实现获得确认，可以单独使用：

```text
docs(adr): 记录<决策主题>
```

