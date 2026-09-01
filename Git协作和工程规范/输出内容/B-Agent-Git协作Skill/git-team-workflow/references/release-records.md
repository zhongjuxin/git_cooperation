# 版本、CHANGELOG、ADR 与 Development Log：Agent 决策参考

## 普通开发

- 不改 VERSION；
- 不改 CHANGELOG；
- 不添加 [Unreleased]；
- 在 PR 中说明是否有用户可见影响；
- 发现长期技术取舍时提出 ADR 建议，等待人确认。

## 正式发布

只有用户明确提出准备发布时：

1. 汇总上个发布点以来已合入的 PR、Commit、ADR、测试和部署信息；
2. 判断兼容性；
3. 建议 MAJOR.MINOR.PATCH；
4. 等待确认；
5. 更新唯一版本源和 CHANGELOG 的一个正式版本章节；
6. 准备发布 Commit/PR；
7. 由用户授权 Tag、Release、Push 和部署。

版本判断：

- PATCH：向后兼容的 Bug 修复；
- MINOR：向后兼容的新功能；
- MAJOR：公共接口、配置、协议、数据、部署或使用方式不兼容。

合并次数、文件数量和 Commit 数量不决定版本号。

## CHANGELOG 记录什么

面向使用者记录新功能、重要修复、配置/API/协议变化、删除或废弃能力、升级迁移和安全影响。不要复制每条 Commit，也不要写格式化、中间失败尝试或开发流水账。

## ADR 记录什么

ADR（Architecture Decision Record）用于长期有效、有明显取舍、未来会约束多个模块的技术决定。它至少说明 Context、Decision、Alternatives、Consequences、Validation 和 References。已确认的 ADR 不直接改写；替代它要新建 ADR 并标记旧 ADR 为 Superseded。

## Development Log 记录什么

只记录最终代码无法还原、但对交接有价值的现象、证据、根因、失败方案、验证和遗留问题。日志不得包含凭证，也不替代 CHANGELOG 或 Commit。
