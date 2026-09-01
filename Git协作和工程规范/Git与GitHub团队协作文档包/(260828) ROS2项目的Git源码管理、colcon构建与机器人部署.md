---
title: ROS2项目的Git源码管理、colcon构建与机器人部署
date: 2026-08-28
tags:
  - ROS2
  - Git
  - colcon
  - 机器人部署
status: draft
---

# ROS2项目的Git源码管理、colcon构建与机器人部署

## 先说结论

ROS 2 项目通常在 Git 中提交“可复现构建所需的源码和清单”，不提交本机生成的 `build/`、`install/` 和 `log/`。

```text
提交Git：
src中的源码包
package.xml
CMakeLists.txt
setup.py / setup.cfg
launch
config
msg/srv/action定义
测试和文档

不提交Git：
build/
install/
log/
```

当前机器人项目推荐的第一阶段部署方式：

```text
GitHub固定Tag或Commit
→ 将源码传到机器人ROS 2工作空间
→ rosdep安装依赖
→ colcon build
→ 新终端source install/setup.bash
→ 非运动性检查
→ 现场人工启动机器人任务
```

后续项目稳定后，再评估预编译包、Debian包、容器或内部软件源。

---

## 1. ROS 2工作空间是什么

ROS 2 workspace 是包含一个或多个 ROS 2 Package 的目录。

典型结构：

```text
robot_ws/
├─ src/
├─ build/
├─ install/
└─ log/
```

最开始通常只有：

```text
robot_ws/src/
```

在工作空间根目录执行 `colcon build` 后生成其余目录。

---

## 2. src、build、install、log分别是什么

### src

源码输入目录，包含 ROS 2 包。

```text
src/
├─ robot_bringup/
├─ arm_controller/
├─ camera_driver/
└─ workpoint_orchestrator/
```

### build

构建中间文件。每个包通常有自己的子目录。

它与操作系统、编译器、构建选项和机器环境相关，不应作为源码输入进入普通 Git。

### install

安装结果和环境脚本。构建成功后可执行：

```bash
source install/setup.bash
```

使 shell 能找到工作空间中的包、库和可执行入口。

### log

每次 colcon 构建或测试产生的日志。它属于运行产物，应单独归档或按需保留，不进入源码仓库。

ROS 2 官方文档对这些目录的职责有明确说明；“不提交 build/install/log”是基于 out-of-source build 的通用工程实践，而不是 ROS 2 文档中的强制法律条款。

---

## 3. colcon是什么

colcon 是 meta-build tool。它负责：

- 发现工作空间中的包；
- 读取包依赖；
- 按拓扑顺序安排构建；
- 调用 CMake、setuptools 等单包构建工具；
- 生成 build/install/log 空间；
- 执行测试。

colcon 不是 C++ 编译器，也不是 Python解释器。

构建：

```bash
cd ~/robot_ws
colcon build
```

开发 Python 或非编译资源时常用：

```bash
colcon build --symlink-install
```

`--symlink-install` 方便 Python、launch、配置等非编译资源快速迭代，但不会让 C++ 修改绕过重新编译。

---

## 4. package.xml为什么必须提交

`package.xml` 是 ROS 2 包的 Manifest，也是工具识别包根目录的重要文件。

它通常包含：

- 包名；
- 版本；
- 描述；
- 维护者；
- 许可证；
- 构建类型；
- 运行依赖；
- 测试依赖。

`rosdep` 和构建工具依赖这些信息。缺失或错误依赖会导致：

- 构建顺序错误；
- 别人无法安装依赖；
- 包只能在作者机器上运行；
- 发布失败。

因此 `package.xml` 属于源码的一部分，必须进入 Git。

---

## 5. C++包和Python包

### C++包

常见结构：

```text
my_cpp_pkg/
├─ CMakeLists.txt
├─ package.xml
├─ include/my_cpp_pkg/
└─ src/
```

通常使用：

```text
ament_cmake
```

创建：

```bash
ros2 pkg create --build-type ament_cmake --license Apache-2.0 my_cpp_pkg
```

### Python包

常见结构：

```text
my_py_pkg/
├─ package.xml
├─ setup.py
├─ setup.cfg
├─ resource/my_py_pkg
└─ my_py_pkg/
```

通常使用：

```text
ament_python
```

创建：

```bash
ros2 pkg create --build-type ament_python --license Apache-2.0 my_py_pkg
```

`setup.py` 可以声明：

- Python模块；
- launch和资源文件；
- `console_scripts` 可执行入口；
- 包元数据。

混合 C++/Python 包可能使用 `ament_cmake_python`，不能简单把两个模板硬拼在一起。

---

## 6. rosdep是什么

rosdep 根据 `package.xml` 中的依赖键，在当前操作系统上安装对应系统包、ROS包或Python包。

初始化通常只需要执行一次：

```bash
sudo rosdep init
rosdep update
```

工作空间安装依赖：

```bash
cd ~/robot_ws
rosdep install --from-paths src --ignore-src -y
```

含义：

- `--from-paths src`：扫描 `src` 下的包；
- `--ignore-src`：工作空间已经包含源码的依赖不重复安装；
- `-y`：自动确认包管理器提示。

rosdep 不会自动猜出源码中没有写进 `package.xml` 的依赖。依赖清单仍由开发者负责。

---

## 7. underlay和overlay

ROS 2 环境可以分层：

```text
underlay：基础ROS 2安装或下层工作空间
overlay：当前开发工作空间
```

例如：

```bash
source /opt/ros/kilted/setup.bash
cd ~/robot_ws
colcon build
```

构建后，在新终端：

```bash
source ~/robot_ws/install/setup.bash
```

`setup.bash` 通常会包含构建时的 underlay 环境和当前 overlay。

`local_setup.bash` 只叠加当前工作空间：

```bash
source ~/robot_ws/install/local_setup.bash
```

官方建议不要在刚刚执行 `colcon build` 的同一终端中 source 新 overlay，最好打开新终端，以减少环境污染和隐藏依赖问题。

---

## 8. Git仓库中保存什么

建议保存：

```text
src/**
package.xml
CMakeLists.txt
setup.py
setup.cfg
resource/**
launch/**
config/**
msg/**
srv/**
action/**
test/**
README.md
CHANGELOG.md
docs/**
```

建议忽略：

```gitignore
build/
install/
log/
```

还应忽略 Python 缓存、编辑器文件、本地环境和运行日志。

---

## 9. ROS 2代码怎么提交

和普通代码一样：

```bash
git switch -c feat/ros2-arm-status develop

# 修改src中的包

git status
git diff
git add src/arm_status/package.xml
git add src/arm_status/setup.py
git add src/arm_status/arm_status/
git add src/arm_status/test/
git diff --cached
git commit -m "feat(ros2): 增加机械臂状态节点"
git push -u origin feat/ros2-arm-status
```

不要提交：

```bash
git add build install log
```

如果这些目录已经被跟踪，参见：

[[(260828) gitignore、已跟踪文件清理与Git LFS实操]]

---

## 10. 在开发机还是机器人上构建

有三种方式。

### 方案A：源码传到机器人后构建，当前最容易落地

优点：

- 构建环境就是实际运行环境；
- 避免CPU架构、ROS发行版和系统库不一致；
- 排查直观。

缺点：

- 构建占用机器人资源；
- 部署速度较慢；
- 机器人需要构建工具和依赖；
- 不同时间构建可能受环境漂移影响。

### 方案B：同架构构建机预编译

优点：部署快，机器人更干净。

要求：

- 操作系统兼容；
- CPU架构兼容；
- ROS 2发行版一致；
- 编译器、系统库和依赖兼容；
- 制品可追溯。

### 方案C：标准包或容器

例如 Debian 包、容器镜像、内部软件源。适合成熟项目和多台机器人，但第一阶段成本较高。

---

## 11. 推荐的机器人源码部署流程

### 11.1 固定版本

部署前选择明确 Tag 或 Commit，不使用浮动且未经确认的分支状态。

### 11.2 传输源码

示例目录：

```text
/home/rm/robot_ws/releases/v0.7.0/src/
```

### 11.3 安装依赖

```bash
cd /home/rm/robot_ws/releases/v0.7.0
rosdep install --from-paths src --ignore-src -y
```

生产部署中是否允许自动安装系统依赖，应由部署规范单独决定；不要在机器人执行任务时临时更新大量系统包。

### 11.4 构建

```bash
source /opt/ros/<distro>/setup.bash
cd /home/rm/robot_ws/releases/v0.7.0
colcon build --symlink-install
```

正式发布更偏向普通安装而非依赖源码符号链接，具体按包类型和部署策略决定。

### 11.5 新终端加载环境

```bash
source /home/rm/robot_ws/releases/v0.7.0/install/setup.bash
```

### 11.6 非运动性检查

```bash
ros2 pkg list
ros2 pkg executables <package_name>
ros2 interface show <interface_name>
```

不要在自动构建完成后直接启动机械臂运动节点。

---

## 12. Windows开发机

Windows 的环境脚本不是 `setup.bash`。

典型方式：

```bat
call C:\dev\ros2\local_setup.bat
colcon build --merge-install
call install\local_setup.bat
```

官方 Windows 源码构建示例常用 `--merge-install`，主要是避免 PATH 太长；它并不代表构建更完整，并且会降低包安装隔离性。

如果最终运行环境是 Ubuntu/Orin，Windows 构建通过不能替代 Ubuntu 和机器人端验证。

---

## 13. 版本和日志

ROS 2节点建议能输出：

```text
application_version
git_commit_sha
ros_distro
package_version
build_timestamp
robot_id
```

`package.xml` 中的包版本与整个机器人项目 Release 版本可以不同，但要制定映射规则，避免每个包版本和整车版本完全失联。

---

## 14. 常见问题

### install目录能直接复制到机器人吗

有时可以，但必须保证架构、系统库、ROS发行版和安装路径兼容。第一阶段不要把它当成必然可移植制品。

### Python包修改后每次都要colcon build吗

使用 `--symlink-install` 时，部分Python源码可直接通过符号链接生效；入口、资源、依赖或安装配置变化仍可能需要重建。

### C++修改后需要重建吗

需要重新编译。

### source setup.bash等于安装依赖吗

不是。source只是设置环境变量，依赖安装由系统包管理器、rosdep等完成。

### build/install/log为什么不进Git

它们是由源码和环境生成的构建或日志产物，通常机器相关且可重新生成。应把可复现输入放入Git，而不是把每次生成结果都放进去。

### ROS 2包应该一个仓库一个吗

没有唯一答案。强相关、同版本发布的多个包可以使用一个仓库；可独立发布和复用的包可拆仓库。当前项目先按实际边界治理，不为了形式大量拆仓。

---

## 关联文档

- [[(260828) 机器人项目CI-CD与机器人代码部署方案]]
- [[(260828) gitignore、已跟踪文件清理与Git LFS实操]]
- [[(260828) 机器人项目版本发布——SemVer、RC、Tag、Release与CHANGELOG]]

## 官方参考资料

- [ROS 2 Colcon Tutorial](https://docs.ros.org/en/kilted/Tutorials/Beginner-Client-Libraries/Colcon-Tutorial.html)
- [Creating a ROS 2 Workspace](https://docs.ros.org/en/kilted/Tutorials/Beginner-Client-Libraries/Creating-A-Workspace/Creating-A-Workspace.html)
- [Developing a ROS 2 Package](https://docs.ros.org/en/kilted/How-To-Guides/Developing-a-ROS-2-Package.html)
- [ROS 2 Build System](https://docs.ros.org/en/kilted/Concepts/Advanced/About-Build-System.html)
- [rosdep Tutorial](https://docs.ros.org/en/kilted/Tutorials/Intermediate/Rosdep.html)
- [colcon Workspace](https://colcon.readthedocs.io/en/released/user/what-is-a-workspace.html)

