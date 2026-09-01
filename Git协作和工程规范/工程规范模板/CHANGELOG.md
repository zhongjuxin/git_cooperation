# Changelog

本文件记录正式版本对使用者有影响的变化。当前版本以 [`VERSION`](VERSION) 为准。

普通开发任务不更新本文件。只有负责人明确提出“准备发布”时，才根据上个版本以来的 Commit 和 Pull Request 整理发布内容。

## 发布规则

- 版本号遵循 MAJOR.MINOR.PATCH；
- 版本号必须与 `VERSION`、Git Tag 和 Release 一致；
- 只保留实际使用的分类；
- 使用面向使用者的语言描述结果；
- 不记录琐碎格式化、中间失败尝试和日常开发流水账；
- 不在条目后重复记录作者姓名，作者和审核信息由 Git 保存。

## 发布格式

准备发布时复制并填写以下结构：

```markdown
## [0.1.0] - YYYY-MM-DD

### Added

- 新增的能力。

### Changed

- 已有行为的变化。

### Fixed

- 已修复的问题。

### Removed

- 已移除的能力或接口。

### Security

- 安全相关修复。
```

删除没有内容的分类。存在不兼容变化时，在对应条目中明确影响和迁移方式。

完整发布规则见 [Git 协作与工程规范](docs/engineering/GIT_WORKFLOW.md#13-changelogmd)。

