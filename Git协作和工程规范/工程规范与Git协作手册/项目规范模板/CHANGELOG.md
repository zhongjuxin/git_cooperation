# Changelog

本文件只记录已经确定发布的正式版本对使用者、部署和维护有影响的变化，不设置 [Unreleased]，也不复制日常 Commit 流水。

## 规则

- 普通 Commit 和 PR 不修改本文件；
- 准备正式发布时新增对应版本；
- 版本遵循 MAJOR.MINOR.PATCH；
- 版本号应与项目版本源、Tag 和 Release 一致；
- 只保留有内容的分类；
- 使用面向使用者的语言；
- 不记录格式化、中间失败尝试和每条临时 Commit；
- 作者和审核信息由 Git/PR 保存；
- 不兼容变化必须说明影响和迁移方式。

## 发布模板

准备发布时复制以下结构，不要把示例占位符当成真实发布历史：

```markdown
## [X.Y.Z] - YYYY-MM-DD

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

删除没有内容的分类。完整规则见 [Git Workflow](docs/engineering/GIT_WORKFLOW.md)。
