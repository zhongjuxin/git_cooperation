# 通用工程规范模板实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 Obsidian 参考文献目录中创建一套可复制到任何新工程的“精炼入口规范＋完整工程规范＋配套治理文件”模板。

**Architecture:** 根目录 `PROJECT_RULES.md` 是人和 AI Agent 的首读入口，提供 100～150 行的可执行规则和项目约定区；`docs/engineering/GIT_WORKFLOW.md` 提供完整解释、例子和异常流程。其余文件分别承担版本源、发布记录、贡献流程、ADR、开发记录、忽略规则和 Pull Request 模板职责，避免在一个文件中重复堆砌。

**Tech Stack:** Markdown、Git 文本约定、Obsidian/GitHub 相对链接、PowerShell/FastCtx 只读验证。

**Spec:** `docs/superpowers/specs/2026-08-31-project-engineering-rules-design.md`

## Global Constraints

- 保留原始 `(260828) GPT 5.6 SOL - Git协作,工程规范总结.md`，不得修改、覆盖或删除。
- 模板根目录固定为 `D:\ObsidianRepository\Obsidian笔记\ROS以及国网机器人项目\国网机器人\参考文献\工程规范模板\`。
- `PROJECT_RULES.md` 必须约 100～150 行，以人类快速理解为主，同时给 Agent 明确动作边界。
- `VERSION` 是唯一版本源，初始内容严格为 `0.1.0`。
- 普通任务不修改 `VERSION` 和 `CHANGELOG.md`；仅准备发布时更新。
- Agent 可以自动创建本地 Commit，但所有远端写操作必须人工批准。
- 发现脏工作区时立即停止，不自动 Stash、清理、回退或覆盖。
- 分支模型按项目风险在单主线与双主线之间自适应。
- 相关测试和本次新增测试必须通过；仅可放行有证据的既有无关失败。
- 行为变化必须同步更新相关文档。
- ADR 由 Agent 建议、人确认后创建。
- Development Log 仅高风险或长期项目启用。
- 当前 Obsidian 仓库存在用户已有修改，本计划实施期间不得创建 Git Commit，也不得修改这些已有文件。

---

### Task 1: 创建精炼入口和版本源

**Files:**
- Create: `PROJECT_RULES.md`
- Create: `VERSION`

**Interfaces:**
- Consumes: 设计规格中的权限、分支、版本、测试、文档、ADR 和日志决策。
- Produces: 所有人和 Agent 的首读入口；后续文档必须与其规则一致。

- [ ] **Step 1: 创建 `VERSION`**

文件只包含一行：

```text
0.1.0
```

- [ ] **Step 2: 创建 `PROJECT_RULES.md` 的阅读入口和规则层级**

必须包含以下开头结构：

```markdown
# Project Rules

本文件是本工程的协作入口，供开发人员和 AI Agent 共同使用。

开始任何任务前先阅读本文件。需要具体操作时继续阅读：

- [完整 Git 协作与工程规范](docs/engineering/GIT_WORKFLOW.md)
- [贡献与代码提交说明](CONTRIBUTING.md)
- [ADR 使用说明](docs/adr/README.md)

## 1. 规则层级

- 红线：任何工程都必须遵守。
- 默认做法：项目没有另行约定时执行。
- 按需升级：多人协作、正式发布、部署或软硬件项目启用。
```

- [ ] **Step 3: 写入红线和初始化规则**

精炼版必须明确：

- 开始任务前检查 `git status`；
- 任何脏工作区都立即停止；
- 禁止自动 Stash、Reset、Clean 或覆盖；
- 禁止提交秘密、日志、构建产物、数据和模型；
- 远端写操作一律需要人工批准；
- 非 Git 目录可自动 `git init`；
- 非空目录先分类，禁止盲目 `git add .`；
- `VERSION` 初始化为 `0.1.0`。

- [ ] **Step 4: 写入自适应分支和任务生命周期**

单主线适用于个人实验、小工具和一次性验证。满足多人协作、正式发布、长期维护、设备部署、软硬件联调、多模块集成或 `main` 必须保持可部署中的任意条件时，使用双主线。

生命周期按以下顺序写入：

```text
阅读规则 → 检查状态 → 读取项目约定 → 创建短期分支
→ 最小修改 → 同步文档 → 运行检查 → 检查Diff
→ 原子Commit → 汇报SHA和验证结果 → 等待远端授权
```

- [ ] **Step 5: 写入 Commit、测试、文档、版本、ADR 和日志规则**

必须包含：

- Commit 格式 `<type>(<scope>): <summary>`；
- 按逻辑变化拆分，不按文件数量机械拆分；
- 固定检查加项目现有命令自动发现；
- 既有无关失败的证据要求；
- 使用方式变化时同步文档；
- 普通任务不更新版本和 Change Log；
- 发布时先建议版本升级并等待人确认；
- ADR 先建议后创建；
- 日志不进 Git、不含秘密、具备时间/级别/模块/事件，可部署工程记录版本与 SHA。

- [ ] **Step 6: 写入固定边界的项目约定区**

使用如下标记和字段：

```markdown
<!-- PROJECT-CONVENTIONS:START -->

- 项目名称：初始化时填写
- 项目类型：初始化时填写
- 分支模型：初始化时判断
- 稳定分支：main
- 集成分支：无或 develop
- 版本源：VERSION
- 测试命令：初始化时发现并填写
- 构建命令：初始化时发现并填写
- 是否需要部署验证：初始化时判断
- 是否需要软硬件或现场验证：初始化时判断
- 是否启用 Development Log：初始化时判断
- 项目特有约束：无或具体说明

<!-- PROJECT-CONVENTIONS:END -->
```

- [ ] **Step 7: 验证 Task 1**

验证要求：

- `VERSION` 去除换行后严格等于 `0.1.0`；
- `PROJECT_RULES.md` 在 100～150 行之间；
- 三个相对链接目标在全部任务完成后存在；
- 同时包含“脏工作区立即停止”“本地 Commit 自动”“远端操作需批准”“普通任务不更新版本”四项规则。

---

### Task 2: 整理完整 Git 与工程规范

**Files:**
- Create: `docs/engineering/GIT_WORKFLOW.md`
- Read-only source: `../(260828) GPT 5.6 SOL - Git协作,工程规范总结.md`

**Interfaces:**
- Consumes: 原始详细讨论稿和 `PROJECT_RULES.md` 的核心规则。
- Produces: 所有具体 Git 工作流、发布、回滚、日志和异常场景的正式说明。

- [ ] **Step 1: 建立正式文档框架**

按以下稳定章节顺序编写：

1. 文档定位和阅读方式；
2. 核心原则与权限边界；
3. 新工程初始化；
4. 单主线和双主线选择；
5. 分支命名和生命周期；
6. 一次任务的完整流程；
7. Commit 规范与原子提交；
8. 测试、检查和既有失败；
9. 文档同步；
10. Pull Request 和审核；
11. 合并与分支保护；
12. `VERSION` 与语义化版本；
13. `CHANGELOG.md`；
14. ADR；
15. `.gitignore`、日志和大文件；
16. 部署和可追溯性；
17. 回滚；
18. Hotfix 和现场紧急修改；
19. 旧仓库首次治理；
20. 禁止事项和检查清单。

- [ ] **Step 2: 通用化原始内容**

处理规则：

- 删除“下面先给一版”“你先确认”等聊天语句；
- 删除重复的结论段落；
- 将机械臂、Supervisor、Gateway Broker 等专名改为服务器、设备、软硬件项目等通用案例；
- 保留真机验证作为“软硬件项目附加验证”的代表；
- 保留 `main`、`develop`、短期分支、RC、Hotfix、Tag、Release 的完整例子；
- 不写尚未确认的 GitHub 自动化或固定工具链。

- [ ] **Step 3: 对齐当前已确认规则**

原始讨论稿与本次确认不一致时，以本次规格为准：

- 统一 `VERSION` 文件作为唯一版本源；
- 普通任务不更新 `CHANGELOG.md`；
- 发布时才更新版本和 Change Log；
- 脏工作区任何修改都立即停止；
- 检查通过后自动创建本地 Commit；
- 远端写操作必须人工批准；
- 既有无关测试失败有证据时可以提交；
- ADR 必须先由人确认；
- Development Log 按风险启用。

- [ ] **Step 4: 提供可复制的实际示例**

至少包括：

- 单主线和双主线流程；
- `feat/`、`fix/`、`hotfix/`、`refactor/`、`docs/`、`test/`、`chore/` 命名；
- Conventional Commits 简化格式；
- Pull Request 描述模板；
- MAJOR、MINOR、PATCH 和 RC 示例；
- Change Log 示例；
- ADR 示例；
- `.gitignore` 示例；
- 部署记录字段；
- Hotfix 流程；
- 旧仓库安全治理顺序。

- [ ] **Step 5: 验证 Task 2**

检查：

- 不出现“你先确认”“这一版只讨论”等聊天语句；
- 不依赖国网机器人项目专名才能理解；
- 20 个章节主题全部存在；
- 与 `PROJECT_RULES.md` 的关键规则没有矛盾；
- 使用 `../../PROJECT_RULES.md` 等有效相对链接返回入口。

---

### Task 3: 创建贡献、发布和决策模板

**Files:**
- Create: `CONTRIBUTING.md`
- Create: `CHANGELOG.md`
- Create: `docs/adr/README.md`
- Create: `docs/development/DEVELOPMENT_LOG.template.md`
- Create: `templates/PULL_REQUEST_TEMPLATE.md`

**Interfaces:**
- Consumes: `PROJECT_RULES.md` 和完整规范。
- Produces: 团队实际协作和文档记录所需的短模板。

- [ ] **Step 1: 创建 `CONTRIBUTING.md`**

必须包含：

- 开始前阅读规则；
- 脏工作区停止；
- 选择正确分支基线；
- 最小修改和文档同步；
- 测试和检查；
- 原子 Commit；
- 本地完成后汇报；
- Push/PR/合并/发布的人工批准边界；
- 链接精炼版和完整规范。

- [ ] **Step 2: 创建 `CHANGELOG.md`**

只提供发布结构，不放虚构版本历史：

```markdown
# Changelog

本文件只在准备发布时更新。当前版本见 `VERSION`。

## 发布格式

## [0.1.0] - YYYY-MM-DD

### Added
### Changed
### Fixed
### Removed
### Security
```

明确空分类应在实际发布时删除，普通任务不得追加流水账。

- [ ] **Step 3: 创建 ADR 使用说明**

包括触发条件、不需要 ADR 的情况、编号命名、状态，以及完整模板：Status、Context、Decision、Alternatives、Consequences、Validation。

- [ ] **Step 4: 创建 Development Log 模板**

模板字段：日期、背景、现象、证据、根因、采取的措施、验证结果、失败方案、遗留问题、关联 Commit/版本。明确不记录琐碎日常修改。

- [ ] **Step 5: 创建 Pull Request 模板**

字段：修改背景、修改内容、明确未修改、风险、验证、文档、版本影响、回滚、AI 辅助说明、检查清单。明确该模板只在多人协作工程中复制到 `.github/`。

- [ ] **Step 6: 验证 Task 3**

检查所有链接存在；所有模板不包含真实人员、真实版本日期、机器人专名或秘密；Change Log 没有虚构发布记录。

---

### Task 4: 创建通用 `.gitignore`

**Files:**
- Create: `.gitignore`

**Interfaces:**
- Consumes: 日志、大文件、秘密和生成物红线。
- Produces: 新工程的通用忽略基线，项目初始化时允许按技术栈补充。

- [ ] **Step 1: 写入通用忽略分类**

至少覆盖：

- `.env`、私钥和本地秘密；
- Python 缓存和虚拟环境；
- Node.js 依赖、缓存和构建输出；
- Rust/C/C++/CMake 常见构建目录；
- 日志、运行目录、覆盖率和测试缓存；
- IDE、操作系统和临时文件；
- 数据集、模型、视频、Core Dump 等常见大文件类型。

- [ ] **Step 2: 保留必要例外说明**

使用注释说明：

- `.gitignore` 是通用起点，初始化时按工程实际调整；
- 固定的小型测试样例可以通过项目规则显式纳入；
- 已被跟踪的文件不会因为新增忽略规则自动停止跟踪；
- 禁止用忽略规则隐藏应该进入 Git 的源码和必要配置。

- [ ] **Step 3: 验证 Task 4**

检查 `.gitignore` 不忽略 `VERSION`、Markdown、源码或常规 YAML；确认秘密、日志和主要生成目录被覆盖。

---

### Task 5: 全局一致性和链接验证

**Files:**
- Verify: all files under template root
- Do not modify: original source document

**Interfaces:**
- Consumes: Tasks 1–4 全部产物。
- Produces: 可交付、可复制的模板包。

- [ ] **Step 1: 验证文件清单**

确认以下文件全部存在：

```text
PROJECT_RULES.md
VERSION
CHANGELOG.md
CONTRIBUTING.md
.gitignore
docs/engineering/GIT_WORKFLOW.md
docs/adr/README.md
docs/development/DEVELOPMENT_LOG.template.md
templates/PULL_REQUEST_TEMPLATE.md
docs/superpowers/specs/2026-08-31-project-engineering-rules-design.md
docs/superpowers/plans/2026-08-31-project-engineering-rules.md
```

- [ ] **Step 2: 验证相对链接**

提取所有本地 Markdown 链接，按链接所在文件目录解析，确认目标存在。忽略示例中的占位 URL，不允许存在指向当前电脑 Obsidian 绝对路径的正式链接。

- [ ] **Step 3: 扫描占位符和对话痕迹**

允许的模板占位内容仅限 `YYYY-MM-DD`、项目约定初始化值和模板字段。禁止 `TODO`、`TBD`、`你先确认`、`以后再写`、`待补充` 等未完成内容。

- [ ] **Step 4: 交叉检查规则一致性**

在 `PROJECT_RULES.md`、`GIT_WORKFLOW.md` 和 `CONTRIBUTING.md` 中分别核验：

- 脏工作区立即停止；
- 本地 Commit 自动；
- 远端写操作人工批准；
- 普通任务不更新版本和 Change Log；
- 文档与行为同步；
- ADR 先确认；
- 历史无关测试失败的证据要求。

- [ ] **Step 5: 验证精炼长度和版本**

确认 `PROJECT_RULES.md` 为 100～150 行；`VERSION` 为 `0.1.0`；`CHANGELOG.md` 没有已发布的虚构版本。

- [ ] **Step 6: 核验原始文件未修改**

只读检查原始详细讨论稿仍存在。本次不得为清理当前 Obsidian Git 状态而重命名、恢复、暂存或提交任何文件。

- [ ] **Step 7: 最终交付报告**

报告：创建的文件、核心规则、验证结果、未创建 Git Commit 的原因，以及如何把模板复制到新工程。

