---
title: gitignore、已跟踪文件清理与Git LFS实操
date: 2026-08-28
tags:
  - Git
  - gitignore
  - Git-LFS
  - 仓库治理
status: draft
---

# gitignore、已跟踪文件清理与Git LFS实操

## 先说结论

`.gitignore` 只影响“尚未被 Git 跟踪”的文件。

已经 Commit 过的日志即使后来写入 `.gitignore`，仍会继续被跟踪。这不是 Git 缺陷，而是 Git 有意区分：

```text
未跟踪文件：可以被.gitignore忽略
已跟踪文件：继续跟踪，除非显式从索引移除
```

停止跟踪但保留本地文件：

```bash
git rm --cached path/to/file
```

停止跟踪整个目录但保留本地目录：

```bash
git rm -r --cached path/to/directory
```

然后补充 `.gitignore` 并 Commit。

这只解决“未来不再跟踪”，不会删除历史 Commit 中的旧日志。历史清理属于团队级高风险操作，不能因为仓库大就直接删除 `.git`。

---

## 1. .gitignore是什么

`.gitignore` 用于声明：

> 哪些有意保持为未跟踪状态的文件或目录，不应出现在普通 Git 状态和提交中。

典型对象：

- 日志；
- 缓存；
- 构建目录；
- 临时文件；
- 本地环境；
- 私密配置；
- 编辑器文件；
- ROS 2构建产物。

`.gitignore` 本身应进入 Git，让团队共享相同规则。

---

## 2. 三类忽略规则

### 仓库共享规则

放在：

```text
.gitignore
```

适用于所有开发者，例如 `build/`、`shared/runs/`。

### 只适用于当前本地仓库

放在：

```text
.git/info/exclude
```

适合个人本地临时文件，不提交给团队。

### 当前用户所有仓库的全局规则

由 `core.excludesFile` 指定，适合操作系统或编辑器文件，例如 `.DS_Store`。

团队规范不要依赖每个人都正确配置全局 ignore，项目必须忽略的内容仍写入仓库 `.gitignore`。

---

## 3. 机器人项目.gitignore示例

```gitignore
# Python
__pycache__/
*.py[cod]
.pytest_cache/
.mypy_cache/
.ruff_cache/
.venv/
venv/

# ROS 2 / colcon
build/
install/
log/

# 运行日志和执行结果
logs/
shared/runs/
*.log
*.ndjson

# 相机、视频和临时采集
captures/
recordings/
*.bag
*.db3

# 本地环境和秘密
.env
.env.*
!.env.example
config/local/
*.pem
*.key

# 编辑器和系统
.vscode/
.idea/
.DS_Store
Thumbs.db

# 临时文件
tmp/
temp/
*.tmp
*.swp
```

是否忽略 `.vscode/` 要看团队是否希望共享调试配置。若共享，不能整目录忽略，应只忽略个人状态文件。

ROS bag、相机照片和视频是否忽略要结合实际扩展名调整。

---

## 4. 为什么已经跟踪的文件仍出现

例如日志已经提交：

```text
shared/runs/task/events.ndjson
```

后来加入：

```gitignore
shared/runs/
```

Git 仍然跟踪它，因为 `.gitignore` 不会改变已有索引和历史。

检查文件是否被跟踪：

```bash
git ls-files -- shared/runs/task/events.ndjson
```

如果有输出，说明它已经被跟踪。

检查忽略规则：

```bash
git check-ignore -v path/to/untracked-file
```

该命令适合分析某个未跟踪文件被哪条规则忽略。

---

## 5. 停止跟踪但保留本地文件

### 单个文件

```bash
git rm --cached path/to/file.log
```

### 整个目录

```bash
git rm -r --cached shared/runs
```

然后添加忽略规则：

```gitignore
shared/runs/
```

检查：

```bash
git status
git diff --cached
```

Commit：

```bash
git add .gitignore
git commit -m "chore(git): 停止跟踪运行日志"
```

提交会记录“仓库不再保存这些路径”，但本地工作区文件仍然存在。

操作前建议备份重要日志，因为路径写错或不小心遗漏 `--cached` 可能删除工作区文件。

---

## 6. 一次重新应用全部ignore规则

有时仓库有大量错误跟踪文件，可以在确认和备份后：

```bash
git rm -r --cached .
git add .
git status
git diff --cached
```

这会先把全部路径从索引移除，再按当前 `.gitignore` 重新加入应该跟踪的文件。

风险：

- 变更范围可能很大；
- 错误 `.gitignore` 可能导致必要文件没有重新加入；
- 文件模式和大小写变化可能混入；
- 必须仔细检查 `git diff --cached`；
- 不应直接在共享 `main` 上操作。

小范围问题优先使用明确路径，不要一上来对整个仓库执行。

---

## 7. 当前不跟踪不等于历史已清理

执行 `git rm --cached` 后：

- 新版本不再跟踪文件；
- 本地文件可以保留；
- 过去 Commit 中的文件仍存在；
- 仓库历史体积不会立即显著变小；
- 曾泄露的密码仍视为已经泄露。

如果只是少量普通日志，通常先停止未来跟踪即可，不必立即重写全部历史。

---

## 8. 什么时候需要历史清理

考虑清理历史的情况：

- 提交了密码、Token、私钥；
- 大量日志、视频或模型使仓库无法正常克隆；
- 法务或合规要求删除内容；
- 大文件长期占用远端配额；
- 仓库正式启用前进行一次有计划治理。

只因为历史看起来不整齐，不值得承担重写风险。

敏感凭据已经提交时，第一步永远是撤销和轮换凭据；历史清理不能让已经泄露的凭据重新安全。

---

## 9. git filter-repo

`git filter-repo` 用于重写 Git 历史，例如从所有历史 Commit 中删除某个路径。

风险：

- 大量 Commit SHA 改变；
- 分支和 Tag 可能受影响；
- 其他成员旧 Clone 与新历史分叉；
- PR、外部引用和文档中的旧 SHA 失效；
- 远端、Fork和缓存可能仍保留旧对象；
- 通常需要所有成员重新克隆。

官方工具建议在 fresh clone 中执行，并设置安全检查。不要在唯一工作副本中直接加 `--force` 尝试。

团队流程应包括：

```text
1. 立即轮换泄露凭据
2. 冻结仓库写入
3. 完整备份
4. 在fresh clone中制定filter-repo命令
5. 本地验证分支、Tag和构建
6. 通知所有成员
7. 统一替换远端历史
8. 所有成员重新克隆
9. 验证Release、CI和部署
```

本文不提供“一键强推清历史”命令，避免在没有确认仓库状态时造成不可恢复破坏。

---

## 10. Git LFS是什么

Git LFS 是 Git 的大文件扩展。

普通 Git 提交大文件时，每个版本可能作为 Git Blob 留在历史中。LFS 改为：

```text
Git仓库保存小型指针文件
远端LFS存储保存实际大文件内容
```

开发者仍使用普通 `git add/commit/push` 工作流。

---

## 11. Git LFS基本操作

安装后初始化：

```bash
git lfs install
```

选择文件类型：

```bash
git lfs track "*.onnx"
git lfs track "*.pt"
```

这会修改：

```text
.gitattributes
```

必须提交 `.gitattributes`：

```bash
git add .gitattributes
git add models/example.onnx
git commit -m "chore(models): 使用Git LFS跟踪固定模型"
git push
```

检查：

```bash
git lfs ls-files
```

`git lfs track` 不会自动迁移过去历史中的文件。已有历史迁移需要 `git lfs migrate`，同样可能重写历史，应作为团队级操作处理。

---

## 12. 什么适合Git LFS

可以评估：

- 必须与代码版本绑定的固定模型权重；
- 少量标定资源；
- 固定测试输入；
- 无法方便重新生成、但又需要按版本管理的二进制文件。

通常不适合：

- 每次运行生成的日志；
- 大量相机照片；
- 视频；
- 不断增长的数据集；
- ROS bag；
- 临时输出；
- 可以重新构建的 `build/`、`install/`；
- 敏感信息。

这些内容更适合 NAS、对象存储、数据集平台或专用文件服务器。

Git LFS 不是无限容量文件服务器，也有存储、流量、权限和迁移成本。

---

## 13. 什么能提交，什么不能提交

### 应进入Git

- 源代码；
- Shell脚本；
- YAML配置；
- ROS 2源码和Manifest；
- 测试；
- README；
- ADR；
- CHANGELOG；
- 少量固定测试样例；
- `.gitignore` 和 `.gitattributes`。

### 不进入普通Git

- 运行日志；
- 相机采集照片；
- 视频；
- ROS bag；
- 大型数据集；
- 模型训练输出；
- Core Dump；
- `build/install/log`；
- 缓存；
- 密码和密钥。

### 根据情况决定

| 内容 | 建议 |
|---|---|
| 小型固定测试图片 | 普通Git或LFS，视大小和数量 |
| 固定部署模型 | Git LFS或制品仓库 |
| 大规模训练数据 | 数据集平台/NAS/对象存储 |
| 构建二进制 | Release Artifact/制品仓库 |
| 标定文件 | 小型文本进Git；大文件评估LFS |
| 现场日志 | 独立日志归档，不进Git |

---

## 14. 仓库只剩200MB怎么办

先测量，而不是直接重建仓库：

```bash
git count-objects -vH
```

调查大对象需要专门分析历史，操作前先备份。

处理顺序：

```text
1. 阻止新的日志和大文件继续进入Git
2. 取消当前版本对运行产物的跟踪
3. 把新大文件迁到合适存储
4. 评估历史体积和远端限制
5. 确有必要时统一历史重写
```

不要先删除 `.git`，否则会丢失历史、分支、Tag和追溯信息。

---

## 15. 常见问题

### .gitignore能删除远端文件吗

不能。它只定义忽略规则。需要 `git rm --cached` 并提交。

### git rm --cached会删除本地日志吗

正常不会，它只从索引移除；仍建议先备份并仔细确认路径。

### 停止跟踪后仓库为什么没有立即变小

旧文件仍在历史 Commit 中。

### Git LFS能自动接管以前所有大文件吗

不能。新 tracking 规则不自动转换旧历史。

### 日志能放Git LFS吗

技术上能，但设计上通常不合适。日志是持续增长的运行数据，不是稳定版本资产。

### 删除.git重新init最干净吗

它会丢失全部历史和追溯关系，只能作为经过团队批准的仓库迁移方案，不能作为常规清理手段。

---

## 关联文档

- [[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]
- [[(260828) 机器人项目CI-CD与机器人代码部署方案]]
- [[(260828) ROS2项目的Git源码管理、colcon构建与机器人部署]]

## 官方参考资料

- [gitignore](https://git-scm.com/docs/gitignore)
- [git rm](https://git-scm.com/docs/git-rm)
- [Git LFS](https://git-lfs.com/)
- [git-filter-repo](https://github.com/newren/git-filter-repo)
- [Git filter-branch警告和替代建议](https://git-scm.com/docs/git-filter-branch)

