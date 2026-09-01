---
title: 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG
date: 2026-08-28
tags:
  - Git
  - SemVer
  - Release
  - CHANGELOG
  - 机器人项目
status: draft
---

# 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG

## 先说结论

本项目采用：

```text
语义版本：MAJOR.MINOR.PATCH
Git Tag：vMAJOR.MINOR.PATCH
候选版本：vMAJOR.MINOR.PATCH-rc.N
```

例如：

```text
语义版本       0.7.0
候选Tag        v0.7.0-rc.1
正式Tag        v0.7.0
GitHub Release 机器人项目 v0.7.0
```

`v0.7.0-rc.1` 不是一条命令，而是候选版本的 Tag 名称。

版本只在准备候选测试或正式发布时确定，不要求每个功能分支和每个 Commit 都修改版本号。

---

## 1. SemVer是什么

Semantic Versioning 2.0.0 使用：

```text
MAJOR.MINOR.PATCH
```

### MAJOR

公共接口存在不兼容变化时递增。

机器人项目示例：

- 作业点配置字段结构不再兼容旧 YAML；
- Gateway 控制协议更换且旧客户端无法调用；
- 删除原有命令入口；
- ROS 2 消息或服务接口发生不兼容改变；
- 整体编排生命周期改变且旧模块不能继续使用。

```text
1.8.4 → 2.0.0
```

### MINOR

增加向后兼容的新功能时递增。

示例：

- 新增 `arm_work_N`；
- 新增左臂结构光拍摄；
- 新增 Supervisor 能力；
- 新增柜体任务；
- 新增可选配置字段，旧配置仍可使用。

```text
0.6.3 → 0.7.0
```

### PATCH

只包含向后兼容问题修复时递增。

示例：

- 修复错误退出码；
- 修复 Claim/Finish 时序；
- 修复日志路径；
- 修复进程残留；
- 修正配置或位姿错误；
- 修正文档。

```text
0.7.0 → 0.7.1
```

PATCH 不代表机械风险低。位姿只改一行也可能造成碰撞，仍需真机验证。

---

## 2. 0.x版本的含义

SemVer 规定 `0.y.z` 属于初始开发阶段，公共 API 不应被视为已经稳定。

这不等于可以随意修改。项目内部仍应按 MAJOR/MINOR/PATCH 的思想记录变化，等接口和部署流程稳定后再发布 `1.0.0`。

---

## 3. RC是什么

RC 通常表示 Release Candidate，候选发布版。

SemVer 中 `rc` 不是特殊保留关键字，而是一个合法的预发布标识符。项目约定统一使用：

```text
0.7.0-rc.1
0.7.0-rc.2
```

对应 Git Tag：

```text
v0.7.0-rc.1
v0.7.0-rc.2
```

预发布版本的优先级低于对应正式版本：

```text
0.7.0-rc.1 < 0.7.0-rc.2 < 0.7.0
```

### 候选版本用途

- 固定准备真机验证的代码；
- 让日志记录明确版本；
- 验证失败后保留失败版本证据；
- 避免一直测试浮动的 `develop`；
- 允许准确复现实验。

---

## 4. 推荐发布流程

```text
1. 功能PR合入develop
2. develop完成离线集成检查
3. 更新CHANGELOG的Unreleased内容
4. 创建候选Tag v0.7.0-rc.1
5. 部署机器人并真机验证
6. 失败：修复后创建v0.7.0-rc.2
7. 通过：创建develop → main的Release PR
8. 合并main
9. 在main创建正式Tag v0.7.0
10. 创建GitHub Release
11. 机器人部署正式Tag
12. 记录部署结果和回滚版本
```

### 创建候选Tag

```bash
git switch develop
git pull --ff-only origin develop
git tag -a v0.7.0-rc.1 -m "机器人项目v0.7.0候选版本1"
git push origin v0.7.0-rc.1
```

### 创建正式Tag

```bash
git switch main
git pull --ff-only origin main
git tag -a v0.7.0 -m "机器人项目v0.7.0"
git push origin v0.7.0
```

正式 Tag 一旦推送，不移动、不删除后重新使用。如果发现问题，发布新 PATCH。

---

## 5. Tag和Release的关系

```text
Commit              真实代码历史点
Tag                 给Commit固定版本名称
GitHub Release      围绕Tag写发布说明并附加制品
CHANGELOG.md         仓库内可移植的版本变更记录
```

Tag 可以独立存在；Release 必须选择一个 Tag 或在创建时创建 Tag。

GitHub 会为 Tag 自动提供源码 ZIP 和 tar.gz，但它们不是项目自行构建的 ROS 2 二进制包。

---

## 6. develop和main如何确定版本号

### 普通develop提交

不需要每次改版本号。

### 准备真机验证

根据本轮变化确定下一个目标版本，并创建 `-rc.N` Tag。

### 合入main

真机验证通过，发布去掉预发布后缀的正式版本。

示例：

```text
当前稳定main：v0.6.3

develop新增左臂拍摄：目标v0.7.0
候选测试：v0.7.0-rc.1
修复后复测：v0.7.0-rc.2
正式发布：v0.7.0

上线后修复超时：v0.7.1
```

---

## 7. CHANGELOG是什么

CHANGELOG 面向人记录每个版本的重要变化，不是 Commit 日志复制。

推荐文件：

```text
CHANGELOG.md
```

推荐结构：

```markdown
# Changelog

本项目遵循Semantic Versioning。

## [Unreleased]

### Added

### Changed

### Fixed

## [0.7.0] - 2026-08-28

### Added

- 增加左臂结构光拍摄流程（负责人：班力泳，PR #23）

### Changed

- Gateway控制权改由Broker统一持有（负责人：班力泳，PR #18）

### Fixed

- 修复Supervisor遗留4109占用恢复次数（负责人：班力泳，PR #21）
```

### 推荐类别

```text
Added       新增
Changed     已有行为变化
Deprecated  即将废弃
Removed     已删除
Fixed       问题修复
Security    安全相关
```

---

## 8. CHANGELOG要不要写修改人

通用规范并不要求每条都写人，因为 Git 和 PR 已保存作者与审核历史。

但你们当前的核心问题之一是“第一眼不知道是谁改的”，因此本项目推荐在重要条目中增加：

```text
负责人 + PR编号
```

推荐：

```markdown
- 增加AA3四点拍摄流程（负责人：班力泳，PR #23）
```

如果 GitHub 用户名稳定，也可写：

```markdown
- 增加AA3四点拍摄流程（@username，PR #23）
```

不建议只写缩写而没有 PR：

```text
-> banned修改
```

因为未来人员未必知道缩写对应谁，也无法直接跳到代码审查记录。

责任归属建议：

- “负责人”表示对该条功能结果负责的人；
- 不一定等于每一个 Commit 的作者；
- 详细作者和审核人仍以 PR 为准。

---

## 9. CHANGELOG记录什么

记录：

- 对用户、部署和运维有影响的新功能；
- 动作或接口的重要变化；
- 重要故障修复；
- 废弃和删除；
- 配置兼容性变化；
- 已知问题；
- 安全相关变化。

不记录：

- 普通错别字；
- 中间失败尝试；
- 每条临时 Commit；
- 无关格式化；
- 本地调试输出；
- 自动生成日志。

---

## 10. Release说明模板

```markdown
# 机器人项目 v0.7.0

## 发布摘要

本版本增加左臂结构光拍摄和AA3四点复核，并修复Supervisor恢复计数问题。

## 新增

- ...

## 修改

- ...

## 修复

- ...

## 配置变化

- ...

## 真机验证

- 机器人：robot-01
- 候选版本：v0.7.0-rc.2
- 验证时间：2026-08-28
- 验证人：...
- 结果：通过

## 已知问题

- ...

## 部署

部署Tag：v0.7.0

## 回滚

上一个稳定版本：v0.6.3
```

---

## 11. Tag误操作

### 只在本地创建，远端看不到

显式推送：

```bash
git push origin v0.7.0
```

### Tag打错Commit但尚未推送

先核实没有其他人使用，再在本地删除并重新创建。

### Tag已经推送

正式版本不应移动。发布新版本修正，例如：

```text
v0.7.0有问题
→ 修复
→ 发布v0.7.1
```

### 在Tag上直接开发

检出 Tag 后通常是 detached HEAD。需要修复时从 Tag 新建分支：

```bash
git switch -c hotfix/issue-name v0.7.0
```

---

## 12. 部署记录

每次正式部署至少记录：

| 字段 | 示例 |
|---|---|
| 机器人 | `robot-01` |
| Tag | `v0.7.0` |
| Commit SHA | `2e06baac...` |
| 部署时间 | `2026-08-28 14:30` |
| 操作人 | 班力泳 |
| 验证人 | 唐俊豪 |
| 配置 | `robot-01.yaml`对应Commit |
| 测试结果 | 通过 |
| 回滚版本 | `v0.6.3` |

运行日志也应写入 Tag 和 Commit SHA。

---

## 13. 常见问题

### rc是一条Git命令吗

不是，它是项目选择的预发布标识符。

### v0.7.0严格算SemVer吗

严格 SemVer 是 `0.7.0`；`v0.7.0` 是常见 Git Tag 命名。

### 一个Commit就要加PATCH吗

不需要。版本面向一次发布，不面向每条 Commit。

### GitHub Release能代替CHANGELOG吗

不建议。Release 依赖 GitHub 平台，`CHANGELOG.md` 保存在仓库中，更易迁移和查阅。

### 模型或二进制能放Release附件吗

可以评估，但要考虑大小、来源、校验值和长期存储策略。数据集和运行日志不应因此全部塞进 Release。

---

## 关联文档

- [[(260828) Git与GitHub基础概念——分支、Tag、Release和Git Flow]]
- [[(260828) 机器人项目分支策略与Pull Request实操]]
- [[(260828) Git Commit粒度与提交信息规范]]

## 官方参考资料

- [Semantic Versioning 2.0.0](https://semver.org/)
- [Git Tagging](https://git-scm.com/book/en/v2/Git-Basics-Tagging)
- [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
- [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/)

