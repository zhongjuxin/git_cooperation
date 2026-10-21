# Commit 与提交信息

> **什么时候看**：不知道一次修改该交几个 Commit、实现/测试/文档能否放一起，或不知道提交信息怎么写。  
> **核心结论**：一个 Commit 对应一个可以独立说明、审核、验证和回退的逻辑目的，不按文件数和命令次数拆分。

## Commit 粒度的四个判断

准备 Commit 前问：

1. 能否用一句话清楚说明目的？
2. 审核者能否只看这一组变化完成评审？
3. 是否有独立验证方式？
4. 回退它时，会不会误撤销另一项无关能力？

四项基本成立，可以作为一个 Commit。

## 可以放在同一个 Commit 的内容

一个功能通常同时需要：

```text
实现代码
+ 对应测试
+ 必要配置
+ 使用方式变化对应的文档
```

它们共同让一个逻辑变化完整，可以同 Commit。例如：

```text
feat(camera): 增加结构光单次抓拍命令

包含：
- 抓拍实现
- YAML配置
- 单元测试
- README调用方式
```

不能因为修改了四类文件就拆成四个不能独立工作的 Commit。

## 应该拆开的内容

以下变化彼此独立：

```text
修复登录超时
重构日志模块
升级无关依赖
修改项目首页
```

即使来自同一个聊天任务，也应拆分。特别是大范围格式化会淹没真实逻辑，应单独提交或取消。

## 不完整 Commit 与 WIP

个人分支可以用 Commit 保存阶段进度，但准备 PR 前应清理不能独立说明的 `WIP`、`try again`、`fix typo`。本规范默认用 Squash Merge，所以过程性 Commit 不会全部进入 `develop`；它们仍应尽量清楚，方便自己回退和 PR 审查。

不要为了让 `git status` 变干净，把编译失败、测试失败且没有明确意义的中间状态当成正式交付。

## 格式

```text
<type>(<scope>): <中文简述>
```

### Type

| Type | 判断 |
|---|---|
| `feat` | 增加使用者或其他模块可用的新能力 |
| `fix` | 修复错误行为 |
| `refactor` | 改内部结构但不改变外部行为 |
| `test` | 只增改测试 |
| `docs` | 只改文档 |
| `chore` | 普通工具、配置、仓库维护 |
| `build` | 构建系统或依赖 |
| `ci` | CI/CD 流程 |
| `perf` | 性能优化 |
| `revert` | 撤销已有 Commit |

“修改了配置”不自动等于 `chore`。如果配置让用户获得新能力，可能是 `feat`；如果修复错误默认值，可能是 `fix`。

### Scope

Scope 是受影响模块或业务域，不是文件名列表：

```text
right-arm
workpoint
gateway
auth
deploy
git
```

项目可以维护自己的常用 Scope，不必为了每个子目录制造新名称。

### Summary

Summary 写“完成了什么”，避免：

```text
update
修改代码
继续修复
最终版
提交一下
```

推荐：

```text
fix(workpoint): 修复claim超时后底盘提前离开
feat(right-arm): 增加旋钮拍照动作
refactor(gateway): 统一控制租约生命周期
docs(git): 解释squash合并的前后效果
```

## 复杂 Commit 的正文

标题不能讲清原因时，在空行后写正文：

```text
fix(session): 修复断线重连后事件重复

旧连接关闭前没有清理订阅，重连后同一事件被处理两次。
本次把订阅生命周期归属到会话对象，并补充断线回归测试。

验证：
- unit tests通过
- reconnect integration test通过

Refs: #123
```

存在不兼容变化时明确写：

```text
BREAKING CHANGE: 配置字段 timeout 改为 timeoutSeconds
```

这只是标记影响；正式发布时仍要按语义版本判断并写 CHANGELOG。

## 暂存决定 Commit 内容

不要把 `git add .` 当默认动作。优先精确暂存：

```bash
git add -- src/module.py tests/test_module.py docs/module.md
git diff --cached
```

同一文件同时有两项变化时，人工可以使用：

```bash
git add -p path/to/file
```

每个 hunk（变更块）决定暂存或跳过。使用前应理解修改关系，不要把一个语法完整性依赖另一块的变化硬拆开。

## 修改最后一次本地 Commit

仅当 Commit 尚未共享且确实属于同一逻辑目的时：

```bash
git add -- <missing-file>
git commit --amend
```

Amend 会生成新 SHA。已 Push 或被他人基于其开发的 Commit，不应随意 Amend 后 Force Push。

## 作者身份

```bash
git config user.name
git config user.email
git log -1 --format=fuller
```

作者应是实际负责和理解修改的人。Agent 不应把作者改成 AI、公共账号或虚假身份。多人共同完成时可按团队规则在正文使用 `Co-authored-by`，但不能用它掩盖实际责任。

## Commit 与其他记录的边界

| 记录 | 内容 |
|---|---|
| Commit | 一次逻辑变化的代码事实 |
| PR | 一批修改的背景、风险、验证和审核 |
| CHANGELOG | 一个正式版本对使用者的影响 |
| ADR | 长期技术选择及取舍 |
| Development Log | 调试证据、失败方案和现场过程 |

每个 Commit 不写 CHANGELOG，也不写 ADR。是否需要这些文档取决于发布和决策性质。
