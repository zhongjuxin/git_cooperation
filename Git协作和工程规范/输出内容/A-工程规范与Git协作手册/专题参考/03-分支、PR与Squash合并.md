# 分支、Pull Request 与 Squash 合并

> **什么时候看**：开始新任务、准备 PR、选择合并方式，或不理解 Squash 会保留/改变什么。  
> **默认策略**：团队项目使用 `main + develop + 短期分支`；普通短期分支通过 PR 使用 Squash and merge 合入 `develop`。

## 分支职责

```text
main      稳定发布线
develop   日常集成线
feat/*    新功能
fix/*     普通修复
hotfix/*  已发布稳定版紧急修复
release/* 发布准备
```

普通工作从最新 `develop` 创建。Hotfix 从 `main` 创建。不要从自己的旧分支继续开多个不相关任务，否则会把旧修改带入新 PR。

## 创建分支

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feat/right-arm-review
```

前后：

```text
执行前：develop → A─B─C（当前）
执行后：develop → A─B─C
        feat/right-arm-review → C（当前）
```

后续 Commit 只推动任务分支。

## 更新个人分支

个人分支开发期间，`develop` 可能前进。可以：

- 不急着同步，等 PR 出现实际冲突再处理；
- Merge 最新 `develop`，保留分支历史；
- 对尚未共享或团队允许重写的个人分支 Rebase 到最新 `develop`。

不要无条件要求每个人每天 Rebase；选择应服从项目规则和是否已共享。

## PR 是什么

PR（Pull Request）是请求把源分支合入目标分支的协作页面。它至少应说明：

- 为什么改；
- 实际改了什么；
- 哪些相邻内容没改；
- 风险和兼容性；
- 执行的测试与结果；
- 文档和 ADR；
- 回滚方式；
- AI 辅助范围和人工核验。

目标分支必须检查清楚。普通任务通常：

```text
feat/* 或 fix/* → develop
```

不是反过来，也不是直接进 `main`。

## Squash 是什么

假设个人分支：

```text
A  初步实现
B  修正方向
C  补充测试
D  根据评审修改
```

普通 Merge 会让 A、B、C、D 都进入公共历史；Squash 生成一个新 Commit S：

```text
个人分支：A─B─C─D
                    \
develop：...─────────S
```

S 包含分支最终代码，但 SHA 与 A/B/C/D 都不同。PR 页面仍可看到讨论、检查和过程记录；`develop` 的长期历史变成“一项 PR 一条清晰记录”。

## 为什么普通 PR 默认 Squash

- 避免 `fix typo`、`try again` 等过程性记录污染公共历史；
- 一个 PR 对应一个可以回退的共享 Commit；
- `git log` 更容易按功能阅读；
- PR 审查过程仍留在平台。

Squash 不代表个人分支的 Commit 可以随便写。清楚的过程 Commit仍有助于阶段保存、回退和评审。

## 不适合强制 Squash 的情况

如果一个 PR 中确实有多个必须长期独立审计和回退的 Commit，Squash 可能不合适。先判断是否应该拆成多个 PR；无法拆分时，再由维护者决定保留 Commit。

发布 PR 不套用普通功能 Squash：发布需要保留 `develop/release` 与 `main` 的历史关系，避免下一次发布重复出现已经发布的 Commit。

## Squash Commit 信息

GitHub 合并前会让你编辑最终标题：

```text
fix(workpoint): 修复claim超时后底盘提前离开
```

正文可以汇总：

```text
- 在awaiting_work阶段立即claim
- 补充working确认
- 增加取消和Ctrl+C清理
- 更新协议说明

验证：
- listener unit tests通过
- arm_work_3现场验证通过
```

不要直接采用 GitHub 自动生成的含糊标题。

## 分支保护

建议对 `main` 和 `develop` 开启：

- 禁止直接 Push；
- 必须 PR；
- 至少一名非作者批准；
- 必须通过 required checks；
- 必须解决 Review 对话；
- 新 Commit 后旧批准失效；
- 禁止 Force Push 和删除。

管理员也应遵守。紧急修复使用 Hotfix，不通过关闭保护来绕过流程。

## 合并后

```bash
git switch develop
git pull --ff-only origin develop
git branch -d feat/right-arm-review
```

远端分支由 PR 页面或明确命令删除。`-d` 只删除本地已合并分支；`-D` 强制删除，即使 Git 认为未合并，也可能丢失引用，使用前必须确认。

Squash 后本地 Git 有时会认为原分支“未合并”，因为公共历史中的 S 不是 A/B/C/D。此时不要机械 `-D`；先确认 PR 已合入、S 含有最终修改且没有仅存于本地的 Commit，再删除。

## Hotfix 简表

```text
main → hotfix/x.y.z → PR到main → Tag/Release
                  └──────────→ 同步到develop
```

Hotfix 包含修复、测试、版本号和对应 CHANGELOG。它服务于已发布稳定版，不用于普通开发线的小问题。
