# Week3 实验报告

**姓名**：邢喜栋
**小组**：team3（组三）

## 一、实验任务

#### 任务 1：编写 Python 服务端和客户端
- 在 `beginner_tutorials` 中定义 `srv/AddTwoInts.srv`（请求 `int64 a`、`int64 b`，响应 `int64 sum`）；
- 完善 `package.xml` 与 `CMakeLists.txt`，让 Catkin 生成 Python 可用的服务类型；
- 编写 `scripts/add_two_ints_server.py` 与 `scripts/add_two_ints_client.py`，完成一次请求与响应。

#### 任务 2：构建车体与传感器的三维 TF 树（重点）
- 用 `scripts/pose_to_tf.py` 订阅 `/turtle1/pose`，发布 `odom → base_link` 动态 TF；
- 用 `tf2_ros` 静态发布器建立 `base_link → laser / imu_link / camera_link → camera_optical_frame` 的安装关系；
- 用 `tf_echo`、`view_frames.py` 检查位姿读数和 TF 树结构。

#### 任务 3：在 RViz 中对比参考系（重点）
- `Fixed Frame` 分别设为 `odom` 与 `base_link`，用 TF 显示的 Axes 辨认车体与相机坐标系；
- 说明两种显示各自的参考系。

#### 任务 4：构建四轮仿真车并录制、回放运动
- 保存并重载 `worlds/week3.world`，用 xacro 定义四轮车 `urdf/four_wheel_car.xacro`；
- 用 `gazebo_ros_skid_steer_drive` 接入 `/cmd_vel`，键盘控制小车运动；
- 用 `rosbag record` 录 `/cmd_vel`、`/odom`、`/tf`、`/tf_static`，关闭 Gazebo 后在 RViz 中用 `rosbag play --clock` 回放轨迹。

## 二、实验环境

沿用第二周的虚拟机与工作空间：

| 项目 | 内容 |
|---|---|
| 虚拟机 | Oracle VirtualBox，主机名 `VirtualBox`，用户 `xxd` |
| 系统 | Ubuntu 20.04（focal） |
| ROS | ROS 1 Noetic，`rosversion -d` 输出 `noetic`，`ros_comm` 1.17.4 |
| 工作空间 | `/home/xxd/catkin_ws`（`src` / `build` / `devel`） |
| 功能包 | `beginner_tutorials`（复用第二周的功能包，本周在其中新增 `srv`、`scripts`、`launch`、`urdf`、`worlds`） |
| 语言 | Python 3.8.10，catkin 0.8.12 |

本周按任务书用 `rosrun`/`roslaunch` 检查并补装的工具：

```bash
sudo apt install ros-noetic-tf2-tools            # tf_echo 的 Python 版、view_frames.py
sudo apt install ros-noetic-gazebo-ros-pkgs      # 已是最新 2.9.3
sudo apt install ros-noetic-ros-control ros-noetic-ros-controllers
sudo apt install ros-noetic-teleop-twist-keyboard
sudo apt install ros-noetic-robot-state-publisher  # 已是最新 1.15.3
```

`ros-noetic-tf2-tools` 装完后版本是 0.7.10，`dpkg -L` 能看到它装的是 `/opt/ros/noetic/lib/tf2_tools/view_frames.py`，而 `tf_echo` 本身在 `/opt/ros/noetic/lib/tf/tf_echo`（属于 `tf` 包），两者不是同一个包，这点在任务二里踩过坑。

## 三、实验过程

### 任务一：编写 Python 服务端和客户端

沿用第二周建好的 `beginner_tutorials`，先看一眼功能包现在的目录结构，确认 `src`、`CMakeLists.txt`、`package.xml` 和上周留下的源码都在：

![](images/01_功能包目录结构.png)

#### 1. 定义服务接口

在功能包里建 `srv` 目录，写服务定义：

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p srv
nano srv/AddTwoInts.srv
cat srv/AddTwoInts.srv
```

`AddTwoInts.srv` 三行分隔的结构：`---` 线上是请求，线下是响应，字段类型都用 `int64`：

```
int64 a
int64 b
---
int64 sum
```

![](images/02_服务定义AddTwoInts.png)

#### 2. 修改 package.xml 与 CMakeLists.txt

`package.xml` 里给服务生成补上依赖：编译期要有 `message_generation`，运行期要有 `message_runtime`；同时把任务二、任务四要用的 `tf2_ros`、`geometry_msgs`、`turtlesim`、`tf` 一并加上（本次一起写进去了，省得后面再改）：

```xml
<build_depend>message_generation</build_depend>
<build_export_depend>message_runtime</build_export_depend>
<exec_depend>message_runtime</exec_depend>
<exec_depend>tf2_ros</exec_depend>
<exec_depend>geometry_msgs</exec_depend>
<exec_depend>turtlesim</exec_depend>
<exec_depend>tf</exec_depend>
```

![](images/03_package_xml服务依赖.png)

`CMakeLists.txt` 要改三处：`find_package` 加 `message_generation`、`add_service_files` 列出 `.srv`、`generate_messages` 声明依赖；`catkin_package` 的 `CATKIN_DEPENDS` 里补 `message_runtime`；最后用 `catkin_install_python` 把两个脚本注册成可执行：

```cmake
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  message_generation
)

add_service_files(
  FILES
  AddTwoInts.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs message_runtime
)

catkin_install_python(PROGRAMS
  scripts/add_two_ints_server.py scripts/add_two_ints_client.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

![](images/04_CMakeLists服务构建配置.png)

#### 3. 编译并确认服务类型生成成功

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
rossrv show beginner_tutorials/AddTwoInts
```

编译输出里能看到 `-- Using these message generators: gencpp;geneus;genlisp;gennodejs;genpy`、`beginner_tutorials: 0 messages, 1 services`，接着逐步打印 `Generating Python code from SRV beginner_tutorials/AddTwoInts`，最后 `[100%] Built target _beginner_tutorials_generate_messages_py`——说明 `AddTwoInts` 的 Python 版本（`beginner_tutorials.srv.AddTwoInts`）已经生成，脚本里可以直接 `from beginner_tutorials.srv import AddTwoInts`。`rossrv show` 回显的同样是 `int64 a / int64 b / --- / int64 sum`，确认接口没问题。

![](images/05_catkin_make生成服务类型.png)

#### 4. 服务端脚本

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p scripts
nano scripts/add_two_ints_server.py
nano scripts/add_two_ints_client.py
chmod +x scripts/add_two_ints_server.py scripts/add_two_ints_client.py
```

服务端的核心是三个动作：初始化节点、用 `rospy.Service` 把服务名 `/add_two_ints` 和类型 `AddTwoInts` 注册给回调、`rospy.spin()` 让节点常驻以便继续接收请求：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle_add_two_ints(req):
    # req.a、req.b 来自客户端请求；服务端在这里完成计算
    result = req.a + req.b
    rospy.loginfo("收到请求 a=%d, b=%d, 计算结果 sum=%d", req.a, req.b, result)
    return AddTwoIntsResponse(sum=result)


def server():
    rospy.init_node("add_two_ints_server")
    # 注册服务名 /add_two_ints，类型 AddTwoInts，回调 handle_add_two_ints
    rospy.Service("/add_two_ints", AddTwoInts, handle_add_two_ints)
    rospy.loginfo("服务端已就绪，等待求和请求 ...")
    rospy.spin()


if __name__ == "__main__":
    server()
```

![](images/06_服务端脚本.png)

#### 5. 客户端脚本

客户端用 `rospy.wait_for_service` 先等服务可用，再用 `ServiceProxy` 按服务类型发起调用，参数从命令行读：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    # 等待服务端 /add_two_ints 上线
    rospy.wait_for_service("/add_two_ints")
    try:
        proxy = rospy.ServiceProxy("/add_two_ints", AddTwoInts)
        resp = proxy(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        rospy.logerr("服务调用失败: %s" % e)


if __name__ == "__main__":
    # 命令行参数：程序名 整数a 整数b
    if len(sys.argv) != 3:
        rospy.loginfo("用法: add_two_ints_client.py <整数a> <整数b>")
        sys.exit(1)

    a = int(sys.argv[1])
    b = int(sys.argv[2])

    rospy.init_node("add_two_ints_client")
    total = add_two_ints_client(a, b)
    rospy.loginfo("%d + %d = %d" % (a, b, total))
```

![](images/07_客户端脚本.png)

#### 6. 运行服务端与客户端

开三个终端：一个 `roscore`，一个跑服务端，一个跑客户端：

```bash
# 终端 A
roscore

# 终端 B
source ~/catkin_ws/devel/setup.bash
rosrun beginner_tutorials add_two_ints_server.py

# 终端 C
source ~/catkin_ws/devel/setup.bash
rosrun beginner_tutorials add_two_ints_client.py 3 7
```

服务端打印"服务端已就绪，等待求和请求 ..."，客户端发出 `3 7` 后，服务端输出 `收到请求 a=3, b=7, 计算结果 sum=10`，客户端收到 `3 + 7 = 10`：

![](images/08_服务端与客户端运行.png)

服务端继续 `spin`，并不退出，所以再发一次 `12 8` 仍然能得到响应，服务端记录的是第二次请求的日志（`a=12, b=8, 计算结果 sum=20`，客户端 `12 + 8 = 20`），说明服务端一次启动可以连续处理多个请求：

![](images/09_第二次请求12加8.png)

用 `rqt_graph` 看这一组通信，图上只有 `/add_two_ints_server` 一个节点（客户端发完就退出了，服务调用也不像话题那样画成节点间的连线）：

![](images/10_rqt_graph服务节点.png)

**运行情况小结**：请求由客户端 `/add_two_ints_client` 发出（命令行两个整数 → `ServiceProxy` 打包成 `AddTwoIntsRequest`），结果由服务端 `/add_two_ints_server` 的回调 `handle_add_two_ints` 计算（`req.a + req.b`），再以 `AddTwoIntsResponse` 返回给客户端显示。两端能通的关键是共用同一份服务定义：`AddTwoInts` 由 `catkin_make` 从 `srv/AddTwoInts.srv` 生成，服务端注册的服务名 `/add_two_ints` 和类型必须与客户端 `ServiceProxy` 里写的完全一致。

### 任务二：构建车体与传感器的三维 TF 树

#### 1. 准备：结束服务端、保留 Master、关掉仿真时间

服务端用 `Ctrl+C` 结束，`roscore` 继续留着；任务二、任务三都用系统时间，所以先把 `/use_sim_time` 显式置为 `false`：

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
rosversion -d
rospack list | grep beginner_tutorials

rosparam set /use_sim_time false
rosparam get /use_sim_time     # 回显 false
```

`rosversion -d` 输出 `noetic`，`rospack list` 能在 `/home/xxd/catkin_ws/src/beginner_tutorials` 找到功能包，说明环境变量没问题：

![](images/11_加载环境与包路径.png)

![](images/14_设置use_sim_time为false.png)

然后起 turtlesim 和键盘控制，等 TF 节点开始发布后再动乌龟：

```bash
rosrun turtlesim turtlesim_node
rosrun turtlesim turtle_teleop_key
```

#### 2. 发布车体动态 TF（pose_to_tf.py）

在 `scripts/` 下新建脚本，订阅 `/turtle1/pose`，把乌龟的平面位姿变成 `odom → base_link` 的变换发出去：

```bash
nano ~/catkin_ws/src/beginner_tutorials/scripts/pose_to_tf.py
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/pose_to_tf.py
ls -l scripts/pose_to_tf.py
```

脚本头部的依赖就是做这件事需要的全部：`tf2_ros` 负责广播，`tf.transformations` 负责把偏航角转成四元数，`turtlesim.msg.Pose` 是订阅的消息类型，`geometry_msgs.msg.TransformStamped` 是发布的变换类型：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import rospy
import tf2_ros
import tf.transformations as tft
from turtlesim.msg import Pose
from geometry_msgs.msg import TransformStamped
```

![](images/12_创建pose_to_tf脚本.png)

节点的处理逻辑：

- 用**第一帧** `/turtle1/pose` 的 `x`、`y` 作为平移原点存下来，之后每次回调都用"当前位姿 − 原点"作为 `odom → base_link` 的平移，这样 `odom` 原点就落在乌龟起步的位置，而不是 turtlesim 画布坐标的 `(5.54, 5.54)`；
- 姿态只取乌龟的偏航角 `theta`，用 `tf.transformations.quaternion_from_euler(0, 0, theta)` 转成四元数（绕 Z 轴的平面转动）；
- `header.frame_id` 写 `odom`，`child_frame_id` 写 `base_link`，`header.stamp` 用当前 ROS 时间戳，每帧用 `TransformBroadcaster.sendTransform()` 发出。

把脚本按第二周的方式加进 `CMakeLists.txt` 的安装列表（`catkin_install_python`），再编译，输出里能看到 `Installing devel-space wrapper .../scripts/pose_to_tf.py`：

![](images/13_catkin_make加入脚本.png)

启动：

```bash
rosrun beginner_tutorials pose_to_tf.py
```

#### 3. 静态发布四个传感器的安装关系

相机按任务书要求"沿车体 X 轴前移 0.20 m、沿 Z 轴上移 0.30 m、方向与车体一致"；雷达装在底盘顶部略靠前，IMU 装在底盘中心正上方 5 cm：

| 父坐标系 | 子坐标系 | 三维平移 (x, y, z) / m | 姿态 (RPY) | 含义 |
|---|---|---|---|---|
| `base_link` | `laser` | (0.100, 0.000, 0.100) | (0, 0, 0) | 雷达在车体前部上方 10 cm，扫描面朝上（与车体同向） |
| `base_link` | `imu_link` | (0.000, 0.000, 0.050) | (0, 0, 0) | IMU 在车体几何中心正上方 5 cm |
| `base_link` | `camera_link` | (0.200, 0.000, 0.300) | (0, 0, 0) | 相机沿 X 前移 20 cm、抬高 30 cm，镜头朝车头方向 |
| `camera_link` | `camera_optical_frame` | (0.000, 0.000, 0.000) | (-1.5708, 0, 0) | 光学坐标系，绕 X 轴 -90° |

四个静态变换写在一个 launch 文件 `launch/sensors_tf.launch` 里，用四个 `tf2_ros/static_transform_publisher` 节点分别发布，一次 `roslaunch` 全部起来：

```bash
roslaunch beginner_tutorials sensors_tf.launch
```

launch 启动后 `rostopic list` 里出现 `/tf_static`，`rosnode list` 能看到 `laser_broadcaster`、`imu_broadcaster`、`camera_broadcaster`、`camera_optical_broadcaster` 四个节点都起来了（`process[...-1]: started with pid [3937]` 一直到 pid [3940]）：

![](images/19_sensors_tf_launch发布静态TF.png)

#### 4. 用 tf_echo 核对各个相对位姿

查询各静态边（父 → 子）：

```bash
/opt/ros/noetic/lib/tf/tf_echo base_link camera_link
/opt/ros/noetic/lib/tf/tf_echo base_link laser
/opt/ros/noetic/lib/tf/tf_echo base_link imu_link
/opt/ros/noetic/lib/tf/tf_echo camera_link camera_optical_frame
```

车体到相机的读数是 `Translation: [0.200, 0.000, 0.300]`，`Rotation: in Quaternion [0.000, 0.000, 0.000, 1.000]`、`in RPY (degree) [0.000, -0.000, 0.000]`——平移正好是任务书要求的 0.2 m / 0.3 m，姿态是单位四元数，说明相机与车体同向：

![](images/20_tf_echo_base_link到camera_link.png)

车体到雷达是 `Translation: [0.100, 0.000, 0.100]`（同向），车体到 IMU 是 `Translation: [0.000, 0.000, 0.050]`：

![](images/21_tf_echo_base_link到laser.png)

![](images/22_tf_echo_base_link到imu_link.png)

相机到光学坐标系是 `Rotation: in Quaternion [-0.707, 0.000, 0.000, 0.707]`、`in RPY (radian) [-1.571, 0.000, 0.000]`、`in RPY (degree) [-90.000, 0.000, 0.000]`，即绕 X 轴（车体横轴）转了 -90°：

![](images/23_tf_echo_camera到optical.png)

按这个 -90°，光学系的三条轴相对 `camera_link` 是：`X_optical` = 车头方向（`X_camera`），`Y_optical` = 车体竖直向下（`-Z_camera`），`Z_optical` = 车体左侧（`Y_camera`）。

这里和 REP 103 的完整约定有差别：标准的光学坐标系要求 `X` 向右、`Y` 向下、`Z` 沿光轴向前，对应的 RPY 应该是 (-90°, 0, -90°)，也就是在绕 X 转 -90° 之后再绕 Z 转 -90°。本次只做了前一半，所以 `Z_optical` 指到车体左侧而不是车头前方。这一点记在下面"问题与改进"里，后续拍图像、做视觉定位时 frame_id 一错坐标就会整体偏 90°，需要改成 `-1.5708 0 -1.5708` 再验一次。

#### 5. 控制乌龟运动，看动态变换怎么变

用键盘节点给乌龟平移、转向，然后对比动之前和动之后的两组读数。

运动前（乌龟停在起点附近，反复刷新数值不变，说明车没动、动态变换也不变）：`odom → base_link` 读到 `Translation: [-0.164, 0.920, 0.000]`、`in RPY (degree) [0.000, -0.000, 0.000]`；同一时刻跨两级查 `odom → camera_optical_frame` 是 `Translation: [0.036, 0.920, 0.300]`、`in RPY (degree) [-90.000, 0.000, 0.000]`：

![](images/25_odom与相机的同步读数.png)

按方向键前进 + 左转之后，`odom → base_link` 变成 `Translation: [0.810, 2.814, 0.000]`、`in RPY (degree) [0.000, -0.000, 110.008]`——平面位置和偏航角都跟着乌龟变了，`z` 和 `roll/pitch` 始终是 0（车体做的是平面运动）：

![](images/26b_odom到base_link转向后.png)

`odom → camera_optical_frame` 同步变成 `Translation: [0.741, 3.002, 0.300]`、`in RPY (degree) [-90.000, 0.000, 110.008]`：

![](images/26_odom到camera_optical_frame.png)

这两个数可以用静态安装关系验算：相机在车体坐标系里是 `(0.200, 0, 0.300)`，绕 Z 转 110.008° 后是 `(0.2·cos110.008°, 0.2·sin110.008°, 0.300) = (-0.068, 0.188, 0.300)`，加到车体位姿 `(0.810, 2.814, 0)` 上得到 `(0.742, 3.002, 0.300)`，与读到的 `(0.741, 3.002, 0.300)` 一致；偏航角也等于车体偏航角（0 + 110.008°）。高度 0.300 一直没变，说明相机相对车体的安装高度不受平面运动影响。

**从 odom 到 camera_optical_frame 经过的坐标系**：

```
odom --(动态, pose_to_tf)--> base_link --(静态)--> camera_link --(静态)--> camera_optical_frame
```

共三级、两个坐标系中转。车体运动只改变第一段 `odom → base_link`（平移和偏航都变），后两段静态安装变换（`base_link → camera_link` 的 0.2/0/0.3、`camera_link → camera_optical_frame` 的 -90°）在运动前后读数完全相同——所以"车体运动改变哪些相对位姿"的答案是：只有以 `odom`（或其他世界系）为基准的那些相对位姿会变，传感器相对车体的位姿不变。

#### 6. 用 view_frames.py 生成 TF 树

```bash
cd ~/catkin_ws/src/beginner_tutorials
rosrun tf2_tools view_frames.py
ls -l frames.pdf frames.gv
xdg-open frames.pdf
```

`view_frames` 监听 5 秒 TF 后输出 `Generating graph in frames.pdf file...`，得到 `frames.gv`（12212 字节）和 `frames.pdf`（1044 字节）：

![](images/24_frames_pdf_TF树.png)

树的结构与任务书里的目标一致，每个子坐标系只有一个父坐标系，四条分支都连通：

- `odom → base_link`：broadcaster 是 `/pose_to_tf`，平均频率 **62.711 Hz**（跟 `/turtle1/pose` 的发布频率一致）；
- `base_link → laser`、`base_link → imu_link`、`base_link → camera_link`、`camera_link → camera_optical_frame`：broadcaster 分别是 `/laser_broadcaster`、`/imu_broadcaster`、`/camera_broadcaster`、`/camera_optical_broadcaster`，频率 **10000 Hz**（静态变换的典型值，只在启动时发一次后持续重发）。

### 任务三：在 RViz 中对比参考系

#### 1. 启动 RViz 并修正 Fixed Frame

保持任务二的 TF 树继续发布，另开终端：

```bash
rosrun rviz rviz
```

RViz 起来后左下角报 `Global Status: Error`，展开提示 `Fixed Frame` 是 `Unknown frame map`——默认的 `map` 在我们这棵树里根本不存在（我们只有 `odom`、`base_link` 和几个传感器系）。把 `Global Options → Fixed Frame` 改成 `odom` 之后状态变回 OK：

![](images/27_RViz启动与FixedFrame报错.png)

#### 2. Fixed Frame = odom，TF 显示用 Axes

添加 `TF` 显示项，把它的 `Reference Frame` 设为 `camera_link`，并勾上 `Axes`（每个坐标系画一套红绿蓝坐标轴）。此时整个画面以 `odom` 为观察基准，`odom` 的坐标轴钉在原点，其余五个坐标系（`base_link`、`camera_link`、`camera_optical_frame`、`laser`、`imu_link`）都按各自的 TF 关系摆进去，标签能辨认出 `camera_link` 与 `camera_optical_frame`：

![](images/28_FixedFrame为odom.png)

移动、转动乌龟时，这几个坐标轴相对 `odom` 整体平移、偏航——因为 `odom → base_link` 这一段在变，挂在 `base_link` 下面的传感器跟着一起动。

#### 3. Fixed Frame = base_link 的对比

把 `Fixed Frame` 换成 `base_link`，画面立刻变成"车不动、世界在动"：`base_link` 固定在视图中心，`odom` 反过来被摆到一边（截图左上能看到 `odom` 的坐标轴偏在别处），`camera_link`、`camera_optical_frame`、`laser`、`imu_link` 的相对位置保持固定，`camera_optical_frame` 紧贴在 `camera_link` 上方（只差 -90° 的旋转、没有平移）：

![](images/29_FixedFrame为base_link.png)

**两种显示的区别**：`Fixed Frame = odom` 时参考系是里程计原点（世界系），适合看车体在地图/里程计里跑了多远、朝哪；`Fixed Frame = base_link` 时参考系是车体本身，适合看各传感器装在车上的相对位置。两次切换只是换了"以谁为基准"来做坐标变换，TF 数据本身没有变，所以 `camera_link` 相对 `base_link` 的 `(0.200, 0.000, 0.300)` 与那条 -90° 的旋转在任何基准下都不会变——这正是静态安装关系的意义：它描述的是零件装在车上的样子，跟车开到哪里无关。

### 任务四：构建四轮仿真车并录制、回放运动

#### 1. 结束前面的进程，准备仿真

把 turtlesim、`turtle_teleop_key`、`pose_to_tf.py`、`sensors_tf.launch` 都按 `Ctrl+C` 结束，只留 `roscore`。补装 Gazebo 相关依赖后，建好目录：

```bash
cd ~/catkin_ws/src/beginner_tutorials
mkdir -p urdf worlds
```

`ros-noetic-gazebo-ros-pkgs`、`ros-control`/`ros-controllers`、`teleop-twist-keyboard` 装好后，`ros-noetic-ackermann-steering-controller`、`ros-noetic-joint-trajectory-controller` 这些依赖包也跟着下来了：

![](images/30_安装gazebo与控制依赖.png)

#### 2. 保存并重载仿真世界

从 Gazebo 空世界起，把这份"只有光和一个地面"的简单场景存成 `worlds/week3.world`，再用 `world_name` 重载：

```bash
gedit ~/catkin_ws/src/beginner_tutorials/worlds/week3.world
```

文件是 SDF 1.6，`<world name="week3">` 里一个平行光 `sun`（`direction -0.5 0.1 -1`）加一个 100×100 的 `ground_plane`（平面法线 `0 0 1`）：

![](images/31_week3_world场景文件.png)

#### 3. 用 xacro 写四轮车

`urdf/four_wheel_car.xacro` 用参数化的方式描述整车：底盘一个长方体（`base_length 0.30`、`base_width 0.22`、`base_height 0.10`），四个轮子用同一个 `wheel` 宏，靠 `px/py` 决定装在哪儿（`wheel_x 0.12`、`wheel_y 0.11`、`wheel_z 0.06`、`wheel_radius 0.06`、`wheel_width 0.04`），四个轮关节命名为 `joint_lf / joint_lr / joint_rf / joint_rr`：

![](images/32_四轮车xacro参数.png)

每个 link 都给了 `visual`（几何体 + 颜色）、`collision`（同尺寸的碰撞体）、`inertial`（质量 + 惯性张量）；轮子是圆柱，`origin rpy="1.57075 0 0"` 把圆柱的轴向从 Z 转到 Y，轮关节是 `continuous`、`axis 0 0 1`、`limit effort="100" velocity="100"`。轮子表面还加了 `<surface><friction><ode><mu1>1.0</mu1><mu2>1.0</mu2></ode></friction></surface>`，避免打滑：

![](images/33_车轮与驱动插件配置.png)

驱动用 skid-steer（四轮差速）插件，把四个轮关节、`/cmd_vel` 输入和 `wheelSeparation`/`wheelDiameter` 一起配上：

```xml
<gazebo>
  <plugin name="skid_steer_drive_controller" filename="libgazebo_ros_skid_steer_drive.so">
    <updateRate>50.0</updateRate>
    <robotNamespace></robotNamespace>
    <leftFrontJoint>joint_lf</leftFrontJoint>
    <leftRearJoint>joint_lr</leftRearJoint>
    <rightFrontJoint>joint_rf</rightFrontJoint>
    <rightRearJoint>joint_rr</rightRearJoint>
    <wheelSeparation>0.22</wheelSeparation>
    <wheelDiameter>0.12</wheelDiameter>
    <commandTopic>cmd_vel</commandTopic>
    ...
  </plugin>
</gazebo>
```

#### 4. 写 launch 文件把仿真拉起来

`launch/week3_car.launch` 里起四个节点：`gazebo_ros/gzserver`（参数 `world_name` 指向 `worlds/week3.world`）、`gazebo_ros/gzclient`、把 xacro 展开结果塞进 `robot_description` 的 `robot_state_publisher`、以及 `gazebo_ros/spawn_model`（`urdf_spawner`）。`/use_sim_time` 设 `true`，`/gazebo/enable_ros_network` 设 `true`：

```bash
cd ~/catkin_ws
source devel/setup.bash
roslaunch beginner_tutorials week3_car.launch
```

启动日志里能看到 `Spawn status: SpawnModel: Successfully spawned entity`、`Starting GazeboRosSkidSteerDrive Plugin (ns = /)`，说明车模已经进场景、插件已挂上：

![](images/34_launch启动与robot_state_publisher报错.png)

#### 5. 键盘控制小车

```bash
rosrun teleop_twist_keyboard teleop_twist_keyboard.py
```

键盘节点默认 `speed 0.5`、`turn 1.0`，用 `i`/`,` 前进后退、`j`/`l` 左右转、`k` 停车。按下去之后 `/cmd_vel` 上的发布者/订阅者关系是：publisher 是 `/teleop_twist_keyboard`，subscriber 是 `/gazebo`，消息类型 `geometry_msgs/Twist`：

![](images/38_cmd_vel订阅者.png)

Gazebo 里的车确实动了，`/odom` 里的 `pose.position` 和 `twist.linear.x` 都随控制变化（静止时 `twist.linear.x` 接近 0，四元数 `w ≈ 0.9999999`），`/clock` 随仿真推进不断更新，界面底部的 `Sim Time` 与 `Real Time` 比例在 0.76～0.95 之间：

![](images/39_odom话题内容.png)

车模在 Gazebo 里的样子（白色底盘 + 四个黑色轮子，落在地面网格上）：

![](images/37_Gazebo中的四轮车.png)

#### 6. 录制运动

让小车走一段"直行 → 转向 → 停车"，同时录四个话题：

```bash
mkdir -p ~/catkin_ws/bag
cd ~/catkin_ws/bag
rosbag record /cmd_vel /odom /tf /tf_static
```

录制时终端会逐条打印 `Subscribing to /cmd_vel`、`/tf`、`/odom`、`/tf_static`，然后 `Recording to '2026-12-15-11-26-33.bag'`；结束后 `ls -lh` 看到这个 bag 约 3.8 MB：

![](images/41_rosbag录制.png)

```bash
rosbag info 2026-12-15-11-26-33.bag
```

| 项目 | 内容 |
|---|---|
| path | `2026-12-15-11-26-33.bag` |
| version | 2.0 |
| duration | 1:23s (83s) |
| size | 3.7 MB |
| messages | 8617 |
| compression | none [5/5 chunks] |
| topics | `/cmd_vel` 300 msgs `geometry_msgs/Twist`；`/odom` 4158 msgs `nav_msgs/Odometry`；`/tf` 4158 msgs `tf2_msgs/TFMessage`；`/tf_static` 1 msg `tf2_msgs/TFMessage` |

![](images/42_rosbag_info.png)

从条数也能看出各话题的节奏：`/cmd_vel` 只有 300 条（按键时才有消息，键与键之间不发），`/odom` 和 `/tf` 都是 4158 条（`/odom` 按 50 Hz 发布，83 s × 50 ≈ 4150），`/tf_static` 只有 1 条（静态变换只发一次）。

#### 7. 关掉 Gazebo，只在 RViz 里回放

```bash
# 结束 gazebo、键盘控制
killall gzserver gzclient
rosnode kill /gazebo /gazebo_gui        # 若节点还在
rosnode list                            # 只剩 /rosout，Master 还在

rosparam set /use_sim_time true
rosparam get /use_sim_time              # true
rosrun rviz rviz
```

RViz 里设 `Fixed Frame = odom`，加 `TF` 显示，再加一个 `Odometry` 显示、`Topic` 选 `/odom`、`Keep` 填 **100**（保留 100 帧历史位姿，才能看出轨迹而不是一个点），`Covariance` 可选：

![](images/44_use_sim_time与play_clock.png)

然后回放：

```bash
cd ~/catkin_ws/bag
rosbag play --clock 2026-12-15-11-26-33.bag
```

`--clock` 让 rosbag 自己把 bag 里的时间发布成 `/clock`，RViz 的 `ROS Time` 就会跟着 bag 走（截图里 `ROS Time` 209.41 而 `Wall Time` 只是几十秒，说明读的是仿真时钟）。回放过程中能看到 `[RUNNING] Bag Time: 209.31... Duration: 63.02... / 83.13...` 的进度，RViz 里车体坐标系沿直线和转向段移动，`Odometry` 显示把它走过的位姿串成一条红色轨迹：

![](images/45_RViz回放轨迹.png)

**这三个话题分别存什么**：

- `/cmd_vel`（`geometry_msgs/Twist`）：控制指令，`linear.x` 是前进速度、`angular.z` 是转向角速度，是最上层的"我想让车怎么走"；
- `/odom`（`nav_msgs/Odometry`）：里程计结果，`pose` 是 `odom` 系下的位姿（位置 + 四元数）连同协方差，`twist` 是当前线速度/角速度——是仿真里"车实际走到哪了"；
- `/tf`（`tf2_msgs/TFMessage`）：动态坐标变换流，这里主要是插件发布的 `odom → base_link`，每帧一条 `TransformStamped`；`/tf_static` 存不随时间变的安装关系（车体各 link、传感器），只发一次但必须一起录下来，否则回放时树是断的。

**回放时的仿真时钟来自哪里**：Gazebo 已经关掉了，`/clock` 不是 Gazebo 发的，而是 `rosbag play --clock` 按 bag 里记录的时间戳重新发布的；`/use_sim_time` 设为 `true` 后，RViz 和所有节点都改用 `/clock` 而不是系统时间，所以回放的速度、时间戳能与录制时一致（`rosbag play` 默认按原速，加 `-r 2` 就是两倍速）。日志里出现的 `Detected jump back in time` 是回放开始/循环时 `/clock` 往回跳导致的，属正常提示。

## 四、遇到的问题与解决方法

### 问题 1：`rosrun tf2_ros tf_echo` 报找不到可执行文件

- **现象**：`[rosrun] Couldn't find executable named tf_echo below /opt/ros/noetic/share/tf2_ros`。
- **原因分析**：`tf_echo` 既不在 `tf2_ros` 里，也不在 `tf2_tools` 里——`ros-noetic-tf2-tools` 装的是 Python 工具（`view_frames.py`、`echo.py`），而 `tf_echo` 是可执行文件，实际位置是 `/opt/ros/noetic/lib/tf/tf_echo`，属于 `tf` 包。所以 `rosrun tf2_ros tf_echo` 和 `rosrun tf2_tools tf_echo` 都找不到它。
- **解决**：`sudo apt install ros-noetic-tf2-tools` 装上 `view_frames.py`；`tf_echo` 直接用绝对路径调用 `/opt/ros/noetic/lib/tf/tf_echo 父 子`，或者 `rosrun tf tf_echo 父 子`。

![](images/15_tf_echo找不到可执行文件.png)

![](images/16_安装tf2_tools.png)

### 问题 2：`static_transform_publisher` 参数写错，`camera_link` 一直不存在

- **现象**：`tf_echo base_link camera_link` 一直报 `"camera_link" passed to lookupTransform argument source_frame does not exist`，同时刷 `TF_DENORMALIZED_QUATERNION: Ignoring transform for child_frame_id "100" ... invalid quaternion (0.000000 0.000000 0.000000 0.000000)`；`rosnode list` 里能看到五个 `static_transform_publisher_1797...` 节点都在跑，`/tf_static` 话题也在，但树就是缺相机。
- **原因分析**：一条 `rosrun tf2_ros static_transform_publisher` 命令里参数个数/顺序写错了（把 `0.10 0.0 0.0 0.10 0 0 0 base_link laser 100` 这种写法当成"平移+四元数+父+子+周期"来用），解析结果把最后的 `100`（周期）当成了 `child_frame_id`，四元数四个分量也不满足模长为 1，于是整条变换被 tf2 丢弃——所以"节点在、话题在、变换无效"。
- **解决**：不用一长串 `rosrun`，改成 `launch/sensors_tf.launch` 里四个 `static_transform_publisher` 节点，每个节点的参数用 `args` 明确定义，一条边一个节点，名字也改成语义化的 `laser_broadcaster`、`imu_broadcaster`、`camera_broadcaster`、`camera_optical_broadcaster`。起来之后 `tf_echo` 立刻读到正确数值。

![](images/17_静态TF参数错误.png)

![](images/18_camera_link不存在.png)

### 问题 3：`tf_echo odom base_link` 报 `odom ... does not exist`

- **现象**：frames 列表里只有 `laser`、`camera_link`、`imu_link`（父都是 `base_link`）和 `camera_optical_frame`，查 `odom → base_link` 时报 `"odom" passed to lookupTransform argument target_frame does not exist`。
- **原因分析**：静态 TF 先起来了，但 `pose_to_tf.py` 还没跑（或者刚跑、`/turtle1/pose` 还没有第一帧），`odom → base_link` 这条动态边根本没人发，`odom` 这个坐标系在树里自然不存在。
- **解决**：先确认 `turtlesim_node` 在跑（`rostopic hz /turtle1/pose` 有 ~62 Hz 的数据），再 `rosrun beginner_tutorials pose_to_tf.py`，等它收到第一帧并开始发布后再查——之后 `tf_echo odom base_link` 就能正常刷读数。

![](images/18b_odom不存在.png)

### 问题 4：`rostopic hz /turtle1/pose` 一直 `no new messages`

- **现象**：`rostopic list | grep pose` 有 `/turtle1/pose`，但 `rostopic hz` 一直打印 `no new messages`；`rosnode info /turtlesim` 最后报 `ERROR: Communication with node[http://VirtualBox:33961/] failed!`。
- **原因分析**：前面为了清理环境 `rosnode kill /turtlesim`，节点从 Master 上注销了，但对应的进程/发布端已经不在，话题名还在列表里只是残留，没有真实的发布者。
- **解决**：重新 `rosrun turtlesim turtlesim_node`（日志会打印 `Spawning turtle [turtle1] at x=[5.544445], y=[5.544445], theta=[0.000000]`），再 `rostopic hz` 就稳定在 61～62 Hz，`pose_to_tf` 也随之恢复发 TF。

![](images/18c_pose无消息.png)

### 问题 5：RViz 一启动就 `Global Status: Error`

- **现象**：`Fixed Frame` 显示 `Unknown frame map`，画面里什么都没有，只有网格。
- **原因分析**：RViz 默认 `Fixed Frame` 是 `map`，而任务二建的树根是 `odom`，没有 `map`。
- **解决**：`Global Options → Fixed Frame` 改成 `odom`（或 `base_link`），状态立刻变 OK，TF 显示正常。

![](images/27_RViz启动与FixedFrame报错.png)

### 问题 6：launch 里 `robot_state_publisher` 起不来

- **现象**：`ERROR: cannot launch node of type [robot_state_publisher/state_publisher]: Cannot locate node of type [state_publisher] in package [robot_state_publisher]`。
- **原因分析**：`robot_state_publisher/state_publisher` 是 Melodic 及更早的写法，Noetic 里可执行文件名就是 `robot_state_publisher`，包名和节点类型不能再用斜杠拼。
- **解决**：把 launch 里的 `type` 改成 `robot_state_publisher`，改完再 `roslaunch` 就能看到 `process[robot_state_publisher-1]: started with pid [...]`。

![](images/34_launch启动与robot_state_publisher报错.png)

### 问题 7：xacro 解析失败 `XML parsing error: not well-formed (invalid token)`

- **现象**：`roslaunch beginner_tutorials week3_car.launch` 直接失败，报 `XML parsing error: not well-formed (invalid token): line 63, column 27 when processing file: .../urdf/four_wheel_car.xacro`，Gazebo 也没起来。
- **原因分析**：给轮子加摩擦系数时 `<friction><ode><mu1>...</mu1><mu2>...</mu2></ode>/friction` 这一行的结束标签写错（`</ode>` 后直接跟了 `/friction`），标签不成对，xacro 是严格的 XML 解析器，遇到就直接报错退出。
- **解决**：改成成对的 `<friction><ode><mu1>1.0</mu1><mu2>1.0</mu2></ode></friction>`，改完先单独 `xacro urdf/four_wheel_car.xacro` 跑一遍确认能输出 XML，再 `roslaunch`。

![](images/36_xacro解析报错.png)

### 问题 8：`gzserver` 起来就退出，`exit code 255`

- **现象**：launch 日志里 `[gazebo-2] process has died [pid 7511, exit code 255, cmd /opt/ros/noetic/lib/gazebo_ros/gzserver -e ode .../worlds/week3.world __name:=gazebo ...]`，Gazebo 窗口里只有空场景。
- **原因分析**：`world_name` 指向的世界文件当时还不可用/内容不对（刚建好目录、文件还没保存或被占用），gzserver 加载 world 失败直接退出；`gazebo_ros` 拿到非零退出码就把节点标记为 died。
- **解决**：确认 `worlds/week3.world` 内容完整（`<sdf>` 根节点闭合、`<world name="week3">` 里有 `sun` 和 `ground_plane`），重新 `roslaunch`；看到 `Physics dynamic reconfigure ready`、`Spawn status: SpawnModel: Successfully spawned entity` 才算真正起来。

![](images/35_gzserver退出码255.png)

### 问题 9：`rostopic echo /cmd_vel` 提示 `no messages received and simulated time is active`

- **现象**：`/cmd_vel` 明明有数据，`echo` 却先刷 `WARNING: no messages received and simulated time is active. Is /clock being published?`。
- **原因分析**：launch 里 `/use_sim_time` 已经是 `true`，`echo` 就按 `/clock` 计时；Gazebo 刚启动时 `/clock` 还没发出来（或者刚好在暂停状态），消息时间对不上就判成"没收到"。
- **解决**：确认 Gazebo 已经在跑（界面底部 `Sim Time` 在涨）、`rostopic hz /clock` 有数据之后再 `echo`；也可以先 `rostopic echo /cmd_vel` 再按键，避免在仿真时钟未就绪的空窗期查看。

![](images/40_仿真时间与clock提示.png)

### 问题 10：`The root link base_link has an inertia specified in the URDF, but KDL does not support a root link with an inertia`

- **现象**：`roslaunch` 时刷这条 WARN，`robot_state_publisher` 仍能工作，但提示建议加 dummy link。
- **原因分析**：xacro 里 `base_link` 既是 TF 树的根，又在 `<inertial>` 里写了质量和惯性张量；KDL（`robot_state_publisher` 内部用它算正运动学）不支持带惯性的根 link。
- **解决**：本次是警告不影响 TF 发布与里程计，先保留（Gazebo 需要 `base_link` 的质量和惯性才能算物理）；规范做法是加一个 `base_footprint` 之类的空 link 当根、把 `base_link` 挂到它下面。这一点记在后续改进里。

![](images/43_KDL根链接警告.png)

## 五、总结与心得

这周做完，把上周只停在"话题通信"的 ROS 用法往前推了一截，主要学到四块：

1. **服务（service）**：搞清楚了 `.srv` 里 `---` 分隔请求和响应，`package.xml` 要 `message_generation`（编译）+ `message_runtime`（运行），`CMakeLists.txt` 要 `add_service_files` + `generate_messages` + `catkin_package(CATKIN_DEPENDS ... message_runtime)`，`catkin_make` 会在 `devel/lib/python3/dist-packages` 下生成 Python 版本的服务类型。服务端用 `rospy.Service(名, 类型, 回调)` 注册、`spin()` 常驻，客户端用 `wait_for_service` + `ServiceProxy`；服务名和服务类型两端必须一致，这点比话题更容易出错。

2. **TF**：理解了 TF 树是"边带位姿的有向树"，每条边都是一个父到子的变换，`odom → base_link` 是动态的（由 `/turtle1/pose` 驱动，62 Hz），`base_link → 传感器` 是静态的（只发一次，10000 Hz 重发）。查相对位姿用 `tf_echo`（注意它在 `tf` 包里），看整棵树用 `view_frames.py`（在 `tf2_tools` 包里），两个包别混。也真正体会到"合成"的意思：`odom → camera_optical_frame` 不是一个节点发的，而是三级边串起来算的，用静态安装关系 `(0.2, 0, 0.3)` 和车体位姿手算，结果和 `tf_echo` 读数完全对得上。

3. **RViz 的 Fixed Frame**：`Fixed Frame` 只决定"以谁为基准显示"，换基准不改变任何 TF 数据。看车跑了多远用 `odom`，看传感器装在哪用 `base_link`；`TF` 显示的 `Reference Frame` 和 `Fixed Frame` 是两个层级的东西，前者是该显示项内部做变换的参考，后者是整个视图的参考。

4. **Gazebo 与 rosbag**：URDF/xacro 描述"长什么样、怎么连"，Gazebo 插件（`libgazebo_ros_skid_steer_drive.so`）负责"怎么动、发什么话题"，`wheelSeparation`/`wheelDiameter` 直接决定里程计算得准不准。rosbag 把 `/cmd_vel`、`/odom`、`/tf`、`/tf_static` 一起录下来，关掉 Gazebo 后靠 `play --clock` 重建 `/clock`，就能在 RViz 里把当时的轨迹重放出来——这也是后面调定位、导航时最常用的手段。

**不足与后续改进**：

- **相机光学坐标系没完全按 REP 103**：本次 `camera_link → camera_optical_frame` 只做了绕 X 的 -90°，读数 `RPY [-90°, 0, 0]`，得到的是 X 前、Y 下、Z 左；标准约定是 `RPY (-90°, 0, -90°)`（X 右、Y 下、Z 前）。后面要接相机图像、做视觉定位时必须改过来，否则 `frame_id` 一换算就整体偏 90°。
- **`pose_to_tf.py` 只处理了平面位姿**：偏航角转四元数、z 恒为 0，够用但不通用；后面接真实底盘（`/odom` 直接给位姿）时应改成订阅 `nav_msgs/Odometry` 并原样转发。
- **`base_link` 带惯性作为根 link**：KDL 会警告，规范做法是加 `base_footprint` 空 link 作根。
- **TF 树还缺 `map`**：现在根是 `odom`，RViz 默认 `map` 每次都报错；等做定位（`amcl`/`gmapping`）后 `map → odom` 要补上，届时三者的区别（世界系 / 里程计系 / 车体系）要再理一遍。
- **没写 launch 把 TF 和仿真串起来**：本周 `sensors_tf.launch`、`week3_car.launch` 是两个文件，键盘控制还是手动 `rosrun`；下一步应该用 `include` 把"仿真 + 车模 + 键盘 + TF"合成一个 launch，一条命令起全套。

## 六、提交内容对照

| 任务 | 需要提交的产物 | 位置 / 对应截图 |
|---|---|---|
| 任务 1 | `srv/AddTwoInts.srv`、`package.xml`、`CMakeLists.txt`、`scripts/add_two_ints_server.py`、`scripts/add_two_ints_client.py`、一次请求与响应截图 | 代码在虚拟机 `~/catkin_ws/src/beginner_tutorials/`；截图见任务一（图 02～10） |
| 任务 2 | `scripts/pose_to_tf.py`、静态 TF 的启动方式（`launch/sensors_tf.launch`）、`frames.pdf`、TF 树说明 | `frames.pdf`、`frames.gv` 在功能包根目录；截图见任务二（图 11～26） |
| 任务 3 | 两种 Fixed Frame 的 RViz 截图与说明 | 见任务三（图 27～29） |
| 任务 4 | `worlds/week3.world`、`urdf/four_wheel_car.xacro`、`2026-12-15-11-26-33.bag`、`rosbag info` 截图、RViz 回放截图 | bag 在 `~/catkin_ws/bag/`；截图见任务四（图 30～45） |
