# 扩展专题：Git LFS、CI/CD 与 ROS2 部署

> **什么时候看**：项目包含大文件、自动化构建/测试/部署，或需要管理 ROS2 源码与机器人目标环境。  
> **定位**：这些是可选扩展，不改变主手册中的 Commit、分支、权限和发布规则。

## Gitignore 与 Git LFS

.gitignore 只影响未跟踪文件。文件一旦进入 Commit，后来添加忽略规则并不会自动从历史移除。

建议忽略：

- .env、本地密钥和机器配置；
- 日志、缓存、构建产物和运行目录；
- ROS2 build/、install/、log/；
- 数据集、视频、模型、ROS bag；
- IDE 个人文件。

确实需要版本管理的大型二进制可评估 Git LFS：

```bash
git lfs install
git lfs track "*.bin"
git add .gitattributes <large-file>
git commit -m "chore(data): 纳入大文件追踪规则"
```

先确认团队和 CI 环境都安装并配置了 LFS。不要用 LFS 掩盖秘密或不应进入仓库的数据。

## CI/CD

CI（Continuous Integration，持续集成）负责每次 Push/PR 自动执行检查，例如：

```text
格式与静态检查
→ 单元测试
→ 类型检查/构建
→ 生成报告
```

CD（Continuous Delivery/Deployment，持续交付/部署）负责把经过批准的版本打包、发布或部署。CI 通过不等于可以部署真实设备；部署仍需要目标环境、权限和回滚方案。

建议：

- PR 必须通过与项目风险匹配的检查；
- CI 使用固定依赖和可追溯版本；
- 将测试命令写入项目文档；
- 失败日志不包含秘密；
- 设备部署保留版本、Commit/Tag、配置和回滚记录。

## ROS2 源码管理

通常提交：

```text
src/源码
package.xml
CMakeLists.txt / setup.py / pyproject.toml
launch、config、resource、测试和必要文档
```

通常不提交：

```text
build/
install/
log/
运行时bag、地图、模型和采集数据（除非另有数据版本方案）
```

常见本地检查：

```bash
colcon build --symlink-install
colcon test
colcon test-result --verbose
```

以项目实际脚本和 ROS2 发行版为准，不要在普通任务中擅自升级工具链。

## 机器人/设备部署最小记录

每次部署至少关联：

- 版本号与 Commit/Tag；
- 目标设备和系统；
- 配置文件版本；
- 执行人和时间；
- 验证步骤与结果；
- 回滚版本和命令；
- 现场未验证的项目。

代码 Push/合并完成不等于设备已更新。未经明确授权，Agent 不连接机器人、不发送动作命令、不修改生产设备。
