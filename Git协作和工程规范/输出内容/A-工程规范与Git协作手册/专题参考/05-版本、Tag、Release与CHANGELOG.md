# 版本、Tag、Release 与 CHANGELOG

> **什么时候看**：准备正式发布、选择 MAJOR/MINOR/PATCH、创建 Tag/Release，或不知道 CHANGELOG 何时该写。  
> **核心规则**：合并分支不等于版本发布；本规范不设置 “[Unreleased]”。

## 开发过程和发布过程分开

```text
Commit / PR / 合入develop = 开发过程
VERSION / CHANGELOG / Tag / Release = 正式交付
```

多个 PR 可以共同组成一个版本。合入一个 PR 不自动升级 Patch，也不自动写 CHANGELOG。

## 语义化版本（Semantic Versioning）

格式：

```text
MAJOR.MINOR.PATCH
```

| 级别 | 什么时候用 | 示例 |
|---|---|---|
| PATCH | 向后兼容的 Bug 修复 | 1.4.0 → 1.4.1 |
| MINOR | 向后兼容的新功能 | 1.4.1 → 1.5.0 |
| MAJOR | 公共接口、配置、协议、数据或使用方式不兼容 | 1.5.0 → 2.0.0 |

“修改很多文件”“重构很大”“新增一个内部模块”本身不决定版本级别；看使用者是否需要改代码、改配置、迁移数据或改变部署方式。

同时有新功能和 Bug 修复时，以影响最大的变化决定版本。

## VERSION 是什么

项目若采用本规范，根目录的 VERSION 文件是唯一版本号源，例如：

```text
1.4.0
```

语言生态需要在 package.json、pyproject.toml 等处写版本时，应从唯一版本源同步，不能让多个文件各自手工维护不同版本。

普通开发任务不要修改 VERSION。准备发布时才更新。

## CHANGELOG 什么时候写

本规范不使用 “[Unreleased]”：

- 普通 Commit 不要求写 CHANGELOG；
- 普通 PR 不要求写 CHANGELOG；
- 只有已经决定发布一个具体版本时，才新增该版本章节；
- 条目写使用者、部署人员和维护者能感知的结果；
- 不复制每条 Commit，不记录格式化和失败尝试；
- 作者、审核和 PR 细节由 GitHub/PR 保存。

发布前可从以下材料整理：

```text
上一个Tag之后的Commit
+ 已合入PR
+ 已确认的ADR
+ 测试和部署记录
```

示例：

```markdown
## [1.5.0] - 2026-09-10

### Added

- 新增作业点监听与机械臂动作编排。

### Changed

- 机械臂子动作统一通过 Broker 管理控制连接。

### Fixed

- 修复 claim 超时后底盘提前离开作业点的问题。
```

只保留有内容的分类；不照搬示例版本到真实历史。

## Tag 和 Release 的区别

- **Tag（标签）**：Git 中指向一个具体 Commit 的稳定名称，例如 v1.5.0；
- **Release（发布）**：GitHub/GitLab 围绕 Tag 展示说明、附件和下载入口；
- **版本号**：对交付物兼容性的承诺，通常采用 MAJOR.MINOR.PATCH。

v1.5.0 中的 v 是命名习惯；SemVer 本体是 1.5.0。Tag 不是自动构建出的 ROS2 二进制或机器人部署包。

## 正式发布流程

双主线项目：

```text
develop通过集成验证
→ 创建release/x.y.z（按项目规则）
→ 更新VERSION和CHANGELOG
→ 完整测试和目标环境验证
→ Release PR合入main
→ 在发布Commit上创建vX.Y.Z Tag
→ 按批准执行Release和部署
→ 把发布结果同步回develop
```

发布 PR 不套用普通功能 PR 的 Squash 规则，避免把发布历史压扁得无法追踪。

所有版本号、Tag、Release、Push、合并和部署动作都要有明确授权。

## 版本发布前检查

- [ ] 已确认发布范围；
- [ ] 已判断兼容性；
- [ ] VERSION 与 CHANGELOG 使用同一个版本；
- [ ] CHANGELOG 只写对使用者有意义的变化；
- [ ] 相关测试、部署和回滚步骤已记录；
- [ ] 没有把未发布的实验内容写进去；
- [ ] Tag 指向正确的发布 Commit；
- [ ] 发布和部署权限已确认。
