# Commit、分支与 PR：Agent 决策参考

## 先判断分支

- 先读取项目规则，不把 main + develop 硬套到所有仓库。
- 多人协作、长期维护、部署或软硬件项目通常使用 main + develop + 短期分支。
- 个人小工具可以 main + 短期分支。
- 普通任务从集成分支创建；稳定版紧急修复从 main 创建 hotfix/*。
- 分支名使用 feat/、fix/、refactor/、test/、docs/、chore/ 或 hotfix/ 加简短小写主题。

## 再判断 Commit 边界

一个 Commit 需要同时满足：

1. 能用一句话说明目的；
2. 可以独立审核；
3. 有独立验证；
4. 回退不会撤销无关变化；
5. 不混入秘密、日志、构建产物和无关格式化。

实现、不可分割的测试、配置和必要文档可以同 Commit。不按文件数量机械拆分。

## 提交信息

格式：

```text
<type>(<scope>): <中文简述>
```

常用 type：feat、fix、refactor、test、docs、chore、build、ci、perf、revert。

摘要写完成了什么，不写 update、final、try again、修改代码等过程词。复杂修改在正文说明原因、方案和验证。

## 暂存和提交权限

优先精确暂存：

```bash
git add -- <task-paths>
git diff --cached
git diff --check
```

只有用户明确要求时创建本地 Commit。Push、PR、合并、Tag 和删除远端引用需要单独授权。

## PR 和 Squash

PR 必须说明背景、修改、未修改、风险、验证、文档、版本影响和回滚方式。普通功能/修复/文档/测试 PR 默认使用 Squash and merge 合入集成分支；Squash 只整理公共历史，不改变最终文件。发布 PR 是否保留完整合并历史以项目规则为准。
