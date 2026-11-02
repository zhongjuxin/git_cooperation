# 结构校验与 HTML 看板

## 边界

脚本只检查结构和引用，不判断知识是否值得保留、结论是否正确或备选方案是否真实。知识正文与 frontmatter 始终是权威来源，HTML 看板只是可重新生成的只读投影。

工具使用 Python 3.10+ 标准库和纯 HTML/CSS/JavaScript，不执行 `npm init`、`pip install`，不创建 `package.json`、虚拟环境或宿主构建配置。脚本相对于 Skill 安装目录，命令从宿主项目根目录执行。

## 写入后的结构校验

标准 `docs/` 布局：

```sh
py -3 .agents/skills/project-memory/scripts/verify_memory.py .
```

macOS / Linux 使用 `python3` 代替 `py -3`。知识目录使用其他名称时，把该目录作为参数：

```sh
py -3 .agents/skills/project-memory/scripts/verify_memory.py project-memory
```

校验范围是七个长期知识目录、`status/current.md`、`status/audit.md` 和 `reports/memory-updates.md`。入口文件、其他报告与交接文件不作为八类知识校验。

解析器接受模板使用的顶层标量、`verification` 一层映射和块列表。流式列表或映射、`|`、`>` 与更深层缩进会被拒绝；本地浏览使用同一受限子集，畸形文件显示为读取错误，不以猜测结果代替。

错误包括必填字段为空或枚举非法、`id` 重复、类型与路径不一致、关联目标不存在、活跃知识的来源路径不存在或越出仓库，以及近期索引条目畸形。单向 `related` 只警告，避免把历史关联缺失误判为内容失效。退出码为 0 表示没有错误；警告不使校验失败。

没有 Python 3.10+ 时，在最终报告中写明校验未运行及原因。Skill 不自动安装 Python，也不以脚本未运行代替人工来源核对。

## 本地看板

生成一份可重复使用的看板：

```sh
py -3 .agents/skills/project-memory/scripts/build_board.py init memory-board.html
```

使用 Chrome 或 Edge 打开 HTML，点击「连接本地目录」，选择宿主项目根目录、标准 `docs/` 或实际知识目录。看板只读扫描七个长期知识目录、当前状态、审计记录和最近修改入口，不读取交接正文。切回浏览器或聚焦时重新扫描。

本地浏览不需要 Node.js、Python 服务器或网络连接。浏览器不支持 File System Access API 时使用下面的离线打包模式。

## 离线打包

```sh
py -3 .agents/skills/project-memory/scripts/build_board.py bundle . memory-board.html
py -3 .agents/skills/project-memory/scripts/build_board.py bundle . memory-board-metadata.html --metadata-only
```

第一个命令嵌入知识正文与最近修改，用于内网或个人离线阅读。第二个命令去掉正文、验证证据和最近修改摘要，但仍保留标题、路径、`scope` 与关联元数据；发布前仍需审查敏感性。

已有输出文件不会被静默覆盖。只有文件带有本看板的生成标记时才允许更新，其他文件需要另选路径，或由使用者明确传入 `--force`。

重新生成看板不更新 `docs/reports/memory-updates.md`，不触发知识审计，也不修改知识文件。
