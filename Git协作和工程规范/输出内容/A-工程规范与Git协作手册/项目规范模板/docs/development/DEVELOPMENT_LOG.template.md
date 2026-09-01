# Development Log

本模板用于长期维护、多人协作、软硬件联调、现场调试或外部接口复杂的项目。启用时复制为同目录的 DEVELOPMENT_LOG.md。

它只记录值得交接和复盘的信息，不记录“修改了文件”“运行了命令”等日常流水账。正式发布变化仍记录在根目录 CHANGELOG.md。

参见 [Project Rules](../../PROJECT_RULES.md) 和 [Git Workflow](../engineering/GIT_WORKFLOW.md)。

---

## YYYY-MM-DD：记录标题

### 背景

任务、环境、目标以及为什么需要留下记录。

### 现象

可观察行为、错误、时间顺序和影响范围。

### 证据

- 日志位置或关键片段；
- 复现步骤；
- 配置和环境；
- 版本号与 Commit SHA；
- 关联 Issue、PR 或实验编号。

### 根因

已经验证的技术原因。仍是推测时明确标注证据不足。

### 采取的措施

实际实施的修改和明确没有修改的相邻范围。

### 验证结果

执行的检查、测试、目标环境验证和实际结果。

### 已验证失败的方案

失败尝试、失败原因和不应重复采用的条件；没有则删除本节。

### 遗留问题

仍未解决的问题、风险、前置条件和下一步；没有则写“无”。

### 关联变更

- Commit：<commit-sha>
- Version：<version-or-not-released>
- ADR：<adr-link-or-none>
