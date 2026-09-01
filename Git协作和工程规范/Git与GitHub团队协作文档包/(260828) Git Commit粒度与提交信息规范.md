---
title: Git Commit粒度与提交信息规范
date: 2026-08-28
tags:
  - Git
  - Commit
  - 机器人项目
status: draft
---

# Git Commit粒度与提交信息规范

## 先说结论

Commit 不按照“修改了几行”或“修改了几个文件”划分，而按照：

> 这一组修改是否只解决一个可以独立说明、独立审核、独立验证和独立回退的逻辑问题。

同一个 Commit 可以同时包含：

```text
实现代码
+ 对应测试
+ 必要配置
+ 对应文档
```

前提是它们都服务于同一个逻辑修改。

不要把以下内容塞进同一个 Commit：

```text
修改右臂位姿
+ 新增左臂拍照
+ 重构Gateway
+ 清理日志
+ 更新会议纪要
```

---

## 1. Commit提交的是什么

Git Commit 默认提交暂存区内容。

```text
工作区修改
→ git add选择本次内容
→ git diff --cached检查
→ git commit创建快照
```

因此，工作区可以同时存在多个任务的修改，但不能直接不检查地全部 `git add .` 后提交。

推荐：

```bash
git status
git diff
git add path/to/relevant-file
git diff --cached
git commit
```

---

## 2. 什么叫原子Commit

一个原子 Commit 应满足：

- 目的可以用一句话说明；
- 修改范围围绕同一个问题；
- 审核人可以独立理解；
- 有明确验证方式；
- 回退后不会连带撤销无关功能；
- 不混入日志、缓存、临时文件和无关格式化；
- Commit 完成后仓库至少保持可理解状态。

原子并不意味着“只能修改一个文件”。

### 合理的单个Commit

```text
目的：修复Supervisor第三次4109仍自动恢复

包含：
- supervise_command.py逻辑修复
- test_supervise_command.py回归测试
- README.md行为说明
```

三类文件一起提交是合理的，因为测试和文档属于同一修复。

### 应拆分的Commit

```text
1. 调整AA1拍照位姿
2. 修改arm_work_8等待时间
3. 重构Gateway Broker
4. 增加ADR
```

它们的风险、审核人、验证方式和回滚方式不同，应拆开。

---

## 3. 什么时候应该Commit

适合 Commit 的时机：

- 一个小问题已经修复；
- 一个函数或模块行为已经完成并通过相应检查；
- 一组测试完整描述一个行为；
- 一次纯文档修改形成完整结论；
- 一个重构步骤保持外部行为不变；
- 即将切换到另一个独立任务之前；
- 即将进行有风险的下一步操作之前。

不适合提交到共享分支的状态：

- 代码语法错误；
- 无法启动且没有说明；
- 混入密码或Token；
- 大量临时调试输出；
- 不知道修改了什么；
- AI生成后没有阅读；
- 把多个任务混在一起；
- 依赖只存在于个人机器但没有记录。

个人短期分支可以存在中间 Commit，但准备 PR 时应整理历史或使用 Squash Merge，让 `develop` 保持清晰。

---

## 4. Commit到底能有多大

没有统一的行数和文件数量上限。

判断问题：

1. 能否用一句标题说明全部修改？
2. 审核人能否一次理解？
3. 是否只有一个验证目标？
4. 是否只有一个回滚理由？
5. 是否能在不带走无关功能的情况下撤销？

如果任意答案为“不能”，就应该拆分。

### 行数很多也可能是一个Commit

例如自动生成一份固定协议 Schema，同时更新对应生成器和测试。只要它们属于一次协议版本变化，可以是同一 Commit。

### 只改两行也可能要拆成两个Commit

一行改右臂速度，另一行修会议文档，它们毫无逻辑关系，应拆开。

---

## 5. 如何只提交部分修改

### 按文件添加

```bash
git add path/to/file1 path/to/file2
```

### 交互式选择修改块

```bash
git add -p
```

常见选项：

```text
y  暂存当前修改块
n  不暂存当前修改块
s  尝试把修改块继续拆小
e  手工编辑要暂存的内容
q  退出
```

在一个文件同时包含两个任务修改时，`git add -p` 很有用。

### 检查暂存内容

```bash
git diff --cached
```

这一步回答：

> 如果现在执行 Commit，究竟会提交什么？

---

## 6. 提交信息格式

推荐使用 Conventional Commits 的简化形式：

```text
<type>(<scope>): <summary>
```

### 第一版Type

| Type | 用途 |
|---|---|
| `feat` | 新功能 |
| `fix` | 问题修复 |
| `test` | 纯测试变更 |
| `docs` | 纯文档变更 |
| `refactor` | 外部行为不变的重构 |
| `chore` | 工具、仓库和非业务维护 |
| `revert` | 撤销已有Commit |

分支前缀可以保持精简，但 Commit Type 可以更细，因为它直接用于历史检索和 CHANGELOG 辅助整理。

### Scope示例

```text
listener
broker
supervisor
gateway
right-arm
left-arm
gripper
camera
arm-work
ros2
config
deploy
docs
```

### 标题示例

```text
feat(arm-work): 增加arm_work_14四点拍摄流程
fix(supervisor): 修复第三次4109仍执行自动恢复
fix(right-arm): 调整开爪与SpinOut执行顺序
test(gateway): 增加租约超时测试
docs(adr): 记录Broker控制权方案
refactor(listener): 拆分作业点状态处理逻辑
chore(git): 忽略运行日志和相机输出
```

---

## 7. Summary怎么写

要求：

- 使用动词；
- 描述实际行为；
- 不写“修改代码”“更新一下”“修复问题”；
- 不写过程感受；
- 不把整个聊天记录塞进标题；
- 尽量让人不打开 Diff 就知道目的。

不推荐：

```text
update
fix bug
修改机器人代码
最终版
AI改的
试一下
```

推荐：

```text
fix(listener): 在动作执行前发送workpoint claim
fix(broker): 延长底盘响应等待时间
feat(left-arm): 增加Origin和Watch位姿入口
```

---

## 8. 什么时候需要Commit正文

简单、显而易见的修改可以只有标题。

复杂修改建议写正文，说明：

- 为什么修改；
- 关键行为变化；
- 明确没有修改什么；
- 如何验证；
- 是否有已知限制。

示例：

```text
fix(supervisor): 修复启动遗留4109占用恢复次数

启动前已经存在的4109允许先恢复，但不计入目标命令运行期间
的三次碰撞额度。目标动作和FUWEI恢复过程仍共享运行期额度。

验证：
- python编译通过
- 恢复模块测试通过16项，Windows POSIX PTY测试跳过
- bash -n recover_to_fuwei.sh通过
```

正文很长并不是目的。只有当标题无法让未来维护者理解背景和验证时才需要正文。

---

## 9. Breaking Change

当修改破坏现有接口或配置兼容性时，应明确标记：

```text
feat(config): 支持多条作业点命令

BREAKING CHANGE: workpoint配置字段由command改为commands，旧配置需迁移。
```

这类修改通常还需要：

- MAJOR版本评估；
- 迁移说明；
- ADR或设计文档；
- 回滚方案；
- 真机验证。

---

## 10. AI辅助代码由谁提交

AI 是工具，不是责任主体。

Commit 作者应是：

- 阅读最终 Diff 的人；
- 对功能负责的人；
- 执行测试的人；
- 能够解释实现和风险的人。

不应使用统一的 `Codex`、`robot`、`rm` 等共享身份作为所有人的正式作者。

PR 可以记录：

```text
AI辅助开发：是
工具：Codex
人工检查：Supervisor状态机、进程组停止和测试
验证：离线测试通过；等待真机验证
责任人：实际提交者
```

---

## 11. 修改最后一次Commit

如果最后一次 Commit 尚未推送，且只需要补充遗漏：

```bash
git add path/to/missing-file
git commit --amend
```

修改标题：

```bash
git commit --amend -m "fix(supervisor): 修复4109恢复计数"
```

如果 Commit 已经推送并被他人基于它继续开发，不应随意 amend 和 Force Push，因为 amend 会创建新的 Commit ID。

短期个人分支确实需要改写历史时，也应先确认没有其他人依赖该分支，并使用更安全的：

```bash
git push --force-with-lease
```

禁止对 `main` 和 `develop` Force Push。

---

## 12. Commit前检查清单

```text
[ ] 当前分支正确
[ ] git status已检查
[ ] git diff已检查
[ ] 暂存区只包含一个逻辑修改
[ ] git diff --cached已检查
[ ] 没有日志、图片、缓存、密码、Token
[ ] 相关测试已运行
[ ] Commit标题清楚
[ ] 复杂修改写了正文和验证信息
[ ] AI生成内容已人工阅读
```

---

## 13. 常见问题

### 每改一行就Commit吗

不需要。完成一个独立逻辑单元再 Commit。

### 一个功能只能有一个Commit吗

不需要。开发分支可以有多个清晰 Commit；合入 `develop` 时可以 Squash。

### 测试应该单独Commit吗

如果测试与功能一起定义同一个行为，通常一起提交。纯测试补充可以独立 `test` Commit。

### README和代码能一起提交吗

如果 README 是同一功能的使用说明，可以一起提交；无关文档要拆开。

### 临时保存进度怎么办

可以在个人短期分支 Commit，但不要让无法运行的临时 Commit直接进入 `develop`。PR合并时使用 Squash，或在推送前整理历史。

### Commit正文为什么看起来很长

正文用于保存原因、行为边界和验证证据，不是每次都需要。复杂硬件行为和故障修复值得写，普通错别字不需要。

---

## 关联文档

- [[(260828) 机器人项目分支策略与Pull Request实操]]
- [[(260828) Git同步合并与冲突处理——fetch、pull、merge、rebase和Squash]]
- [[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]

## 官方参考资料

- [Git记录修改与暂存区](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)
- [git commit](https://git-scm.com/docs/git-commit)
- [git add](https://git-scm.com/docs/git-add)
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)

