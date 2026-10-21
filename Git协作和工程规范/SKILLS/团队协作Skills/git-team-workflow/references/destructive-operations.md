# 危险操作、冲突与恢复：Agent 决策参考

## 默认停止的操作

以下操作会丢工作、删除引用或改写共享历史，不能自动执行：

- reset --hard；
- clean -fd；
- restore 会丢弃的修改；
- amend/rebase 已共享 Commit；
- push --force；
- 删除分支、Tag、Remote；
- 重新初始化或删除 .git；
- 覆盖未知文件、秘密或外部工程目录。

先说明确切目标、影响、备份/恢复路径，取得当前任务的明确确认。

## 冲突

先执行只读检查：

```bash
git status
git log --oneline --graph --decorate --all -n 30
```

正在 Merge 时优先 git merge --abort；正在 Rebase 时优先 git rebase --abort。解决冲突要根据业务判断，不能盲选 ours/theirs。解决后运行相关测试和 git diff --check。

## Reset

- reset --soft <sha>：分支回到 sha，改动在暂存区；
- reset --mixed <sha>：分支回到 sha，改动在工作区；
- reset --hard <sha>：分支、暂存区和工作区一起回到 sha，可能丢数据。

执行前先记录当前 SHA，必要时创建 backup 分支。

## Reflog

git reflog 只读查看本地 HEAD 和分支过去指向的位置。找到疑似丢失的 SHA 后先：

```bash
git branch recovery/<topic> <sha>
```

再决定是否 cherry-pick、merge 或移动分支。Reflog 不是远端备份。

## 已共享错误

已 Push 的错误 Commit，优先 git revert <sha> 生成反向 Commit。Force Push 只有在项目规则允许、用户明确授权并确认远端状态时才考虑，优先 --force-with-lease。
