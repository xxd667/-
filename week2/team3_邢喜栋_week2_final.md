# Week2 实验报告

**姓名**：邢喜栋
**小组**：team3（组三）
## 一、实验任务

#### 任务 1：Linux 常用命令练习
- 目录与文件的创建、查看、移动、删除；
- 文本内容写入与 `grep` 搜索；
- 进程查看与结束；
- 软件包的安装与查询。

#### 任务 2：Python 编程基础
- 编写 `hello.py`，输出一行字符串；
- 编写 `sum.py`，读入两个整数并输出它们的和；
- 用 `python3` 运行脚本并提交结果截图。

#### 任务 3：ROS 环境搭建与基础操作
- 配置 ROS 软件源，安装 `ros-noetic-desktop-full`；
- 完成 rosdep 初始化与 `roscore` 启动，检查环境变量；
- 用 `rosnode`、`rqt_graph` 查看节点与话题关系；
- 运行 turtlesim 小乌龟，用键盘和 `rostopic pub` 控制它运动；
- 创建 catkin 工作空间与功能包，编写并运行自己的 ROS 节点；
- 用命名空间同时运行两个 turtlesim 实例，分别控制。

## 二、实验过程

###  任务一：Linux 常用命令

#### 1. 创建目录与文件

在 home 目录下建一个练习目录，然后在里面建两个子目录和三个文本文件：

```bash
mkdir -p ~/linux_practice && cd ~/linux_practice
mkdir dir1 dir2
touch file1.txt file2.txt file3.txt
echo "hello linux" > file1.txt
ls -l
```

`ls -l` 的结果能看出每个条目的类型和权限：`dir1`、`dir2` 是 `drwxrwxr-x` 的目录，`file1.txt` 是 `-rw-rw-r--`，大小 13 字节（因为 `echo` 把 "hello linux" 写进去了），`file2.txt`、`file3.txt` 是 `touch` 建的空文件，大小 0。

![](images/01_创建目录与文件.png)

#### 2. 移动文件

把两个文件分别挪到两个子目录里，再分别列出子目录看结果：

```bash
mv file1.txt dir1/
mv file2.txt dir2/
ls -l dir1 dir2
```

`dir1` 里只剩 `file1.txt`（13 字节），`dir2` 里只有 `file2.txt`（0 字节）。

![](images/02_移动文件到子目录.png)

#### 3. 删除文件与目录

```bash
rm file3.txt
rm -r dir2
ls -l
```

`rm` 删普通文件，`rm -r` 才能递归删目录（`rm dir2` 会报"是一个目录"）。删完之后 `~/linux_practice` 下只剩 `dir1`，`ls -l` 的总用量从 12 降到 4。

![](images/03_删除文件与目录.png)

到图形界面里核对，`linux_practice` 目录下确实只剩 `dir1` 一个文件夹：

![](images/09_清理后的目录.png)

`dir1` 里是当初移进去的 `file1.txt`：

![](images/10_dir1目录内容.png)

（被删掉的 `dir2` 在删除前是下面这个样子，里面放着移过去的 `file2.txt`：）

![](images/11_dir2目录内容.png)

#### 4. 写入内容并用 grep 搜索

先给文件里写点文字，再做搜索练习：

```bash
echo "Linux is fun" > note.txt
echo "grep searches text" > dir1/file1.txt
echo "hello world" > readme.md
ls -l
```

这一步我把命令敲粘了：`ls -l dir1grep "Linux"` 少了空格，shell 把 `dir1grep` 和 `Linux` 当成两个参数，结果报 `ls: 无法访问 'dir1grep': 没有那个文件或目录`。分两次敲之后，又发现直接 `grep "Linux" .` 会报 `grep: .: 是一个目录`，因为 `grep` 默认只处理文件，要搜目录必须加 `-r`：

```bash
grep "Linux" . -r        # 递归搜索，输出 ./note.txt:Linux is fun
grep "Linux" . -r -n     # 加 -n 显示行号，输出 ./note.txt:1:Linux is fun
grep -rn "Linux" .       # 两个参数合写，效果一样
```

![](images/04_grep搜索.png)

三个写法输出一致，`-n` 的好处是能直接定位到第几行：

![](images/05_grep递归与行号.png)

#### 5. 查看与管理进程

先让 `sleep` 在后台跑，再用 `ps aux` 配合 `grep` 把它找出来：

```bash
sleep 300 &
ps aux | grep sleep
```

`sleep 300 &` 之后 shell 回显了作业号和 PID（`[1] 3878`），`ps aux | grep sleep` 能看到两条：一条是 `sleep 300`，另一条是 `grep --color=auto sleep` 自己。顺带也能看到 `ps aux` 整个输出里的各种系统进程（`/usr/libexec/...`、root 的 `[kworker/...]` 等）。

![](images/06_ps查看进程.png)

用找到的 PID 结束它，再查一次确认进程已经没了：

```bash
kill 3878
ps aux | grep sleep
```

结束之后列表里只剩 `grep` 这一条，shell 还提示了 `[1]+ 已终止 sleep 300`：

![](images/07_kill结束进程.png)

#### 6. 软件包管理

```bash
sudo apt install cowsay
dpkg -l | grep cowsay
```

`apt` 会先解析依赖、建议安装 `filters`、`cowsay-off`，然后安装 `cowsay 3.03+dfsg2-7`（18.5 kB，占用 93.2 kB）。`dpkg -l | grep cowsay` 显示状态是 `ii`，说明已经装上了：

![](images/08_apt安装cowsay.png)

#### 命令小结

| 命令 | 作用 | 本次实验里的用法 |
| --- | --- | --- |
| `mkdir -p` | 递归创建目录（父目录不存在也能建） | `mkdir -p ~/linux_practice` |
| `touch` | 建空文件 / 更新时间戳 | `touch file1.txt file2.txt file3.txt` |
| `echo >` | 把字符串重定向写入文件 | `echo "hello linux" > file1.txt` |
| `ls -l` | 详细列出目录内容（权限、属主、大小、时间） | 每步都用它核对结果 |
| `mv` | 移动 / 重命名 | `mv file1.txt dir1/` |
| `rm` / `rm -r` | 删文件 / 递归删目录 | `rm file3.txt`、`rm -r dir2` |
| `grep -rn` | 递归搜索并显示行号 | `grep -rn "Linux" .` |
| `ps aux \| grep` | 查进程 | 找 `sleep 300` 的 PID |
| `kill` | 按 PID 结束进程 | `kill 3878` |
| `apt` / `dpkg -l` | 装包 / 查已装包 | 装 `cowsay` 并确认 |

### 任务二：Python 编程基础

工作目录是 `~/Week2/task2`，两个脚本都放在这里。

#### 1. hello.py

```python
print("Hello, Python!")
```

```bash
python3 hello.py
```

输出 `Hello, Python!`，说明 Python 环境可用、脚本能被解释执行：

![](images/12_python_hello运行.png)

#### 2. sum.py

用 `nano` 写的两个整数求和，`int(input())` 读入并转成整数，`print` 输出结果：

```python
a = int(input("请输入第一个整数: "))
b = int(input("请输入第二个整数: "))
print(a + b)
```

编辑界面：

![](images/13_nano编写sum.py.png)

运行结果：`2 + 3 = 5`；再跑一次 `78 + (-90) = -12`，负数也能正确相加：

```bash
python3 sum.py
```

![](images/14_python_sum运行.png)

注意脚本要写文件名调用（`python3 sum.py`），不能把数字直接当命令敲进 shell——有一回我在提示符后面直接敲了 `4`，结果报 `4: 未找到命令`。

### 任务三：ROS 环境搭建与基础操作

#### 1. 配置软件源并安装 ROS Noetic

先确认系统版本，再按官网步骤加 ROS 源：

```bash
lsb_release -a
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu focal main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt install -y curl
curl -s https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
sudo apt update
sudo apt install -y ros-noetic-desktop-full
```

`lsb_release -a` 得到 `Ubuntu 20.04.6 LTS`、`Codename: focal`，所以选 `noetic` 这个版本。`apt-key add -` 返回 `OK`，`apt update` 里命中的源包括 `mirrors.bfsu.edu.cn` 的多条以及 `packages.ros.org/ros/ubuntu focal`（842 kB + 62.7 kB 的包索引）。`ros-noetic-desktop-full` 带的依赖很多（boost、qt、opencv、pcl 等一长串），安装过程比较久：

![](images/15_配置ROS源并安装noetic.png)

#### 2. rosdep 初始化（换国内镜像）

`rosdep init` / `rosdep update` 默认要去 `raw.githubusercontent.com` 拉 rosdistro 索引，国内经常连不上。这里换成两个镜像：仓库走 Gitee 上的 rosdistro 备份，索引地址用环境变量指到中科大镜像：

```bash
echo "export ROSDISTRO_INDEX_URL=https://mirrors.ustc.edu.cn/rosdistro/index-v4.yaml" >> ~/.bashrc
source ~/.bashrc
```

之后 `rosdep update` 就能正常拉到各版本的 yaml（截图里能看到 `Query rosdistro index https://mirrors.ustc.edu.cn/rosdistro/index-v4.yaml`，以及从 `gitee.com/.../rosdistro` 下载 `python.yaml`、`ruby.yaml` 等文件，各版本按 EOL 状态被 skip）：

![](images/16_rosdep初始化与roscore.png)

#### 3. 启动 roscore

同一个终端里接着启动 master：

```bash
roscore
```

输出显示 `started roslaunch server http://VirtualBox:39283/`、`ros_comm version 1.17.4`，参数区列出 `/rosdistro: noetic`、`/rosversion: 1.17.4`，然后 `auto-starting new master`、`process[master]: started with pid`、`ROS_MASTER_URI=http://VirtualBox:11311/`、`process[rosout-1]` 起来，最后 `started core service [/rosout]`。这是 ROS 的节点管理器（master）加日志节点（rosout）跑起来了。

#### 4. 查看节点与环境变量

另开一个终端：

```bash
rosnode list
```

只列出 `/rosout` 一个节点——因为此时除了 master 和 rosout，还没有启动其它节点：

![](images/17_rosnode_list.png)

再检查环境变量是否配好：

```bash
env | grep ROS
```

得到 `ROS_VERSION=1`、`ROS_PYTHON_VERSION=3`、`ROSDISTRO_INDEX_URL=https://mirrors.ustc.edu.cn/rosdistro/index-v4.yaml`、`ROS_PACKAGE_PATH=/opt/ros/noetic/share`、`ROS_ETC_DIR=/opt/ros/noetic/etc/ros`、`ROS_MASTER_URI=http://localhost:11311`、`ROS_ROOT=/opt/ros/noetic/share/ros`、`ROS_DISTRO=noetic`，说明 `source /opt/ros/noetic/setup.bash` 生效了：

![](images/18_ROS环境变量.png)

#### 5. 话题通信与 rqt_graph

启动一对示例节点（一个发布、一个订阅），再用图形化工具看它们的关系：

```bash
rosrun <示例包> talker      # 发布者节点
rosrun <示例包> listener    # 订阅者节点
rqt_graph
```

`rqt_graph` 里两个椭圆分别是以 `talker_<PID>_<时间戳>` 和 `listener_<PID>_<时间戳>` 命名的节点，中间用箭头连到 `/chatter` 这个话题，箭头方向是从 talker 指向 listener，说明消息是单向发布的：

![](images/19_rqt_graph话题通信.png)

#### 6. 运行 turtlesim 小乌龟

小乌龟包一开始没装上，补装之后再启动：

```bash
sudo apt install ros-noetic-turtlesim
roscore
rosrun turtlesim turtlesim_node
rosrun turtlesim turtle_teleop_key
```

`turtlesim_node` 的日志是 `Starting turtlesim with node name /turtlesim`、`Spawning turtle [turtle1] at x=[5.544445], y=[5.544445], theta=[0.000000]`，蓝色窗口里出现小乌龟；`turtle_teleop_key` 那个终端提示 `Reading from keyboard`、`Use arrow keys to move the turtle. 'q' to quit.`，在终端里按方向键就能让乌龟走，走过的轨迹会留在窗口里：

![](images/20_turtlesim与键盘控制.png)

#### 7. 创建工作空间与功能包

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws
catkin_make
```

`catkin_make` 会在 `src` 同级建出 `build`、`devel`、`install` 三个目录，并给 `src` 生成指向 `/opt/ros/noetic/share/catkin/cmake/toplevel.cmake` 的软链接。编译配置阶段能确认编译器是 GNU 9.4.0、Python 是 3.8.10、catkin 0.8.12、`BUILD_SHARED_LIBS is on`，最后 `Build files have been written to`：

![](images/21_catkin_make初始化工作空间.png)

把它加进 `.bashrc`，省得每个新终端都要手动 source：

```bash
source ~/catkin_ws/devel/setup.bash
echo "source ~/catkin_ws/devel/setup.bash" >> ~/.bashrc
```

然后创建功能包：

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials roscpp rospy std_msgs
ls beginner_tutorials
```

生成 `package.xml`、`CMakeLists.txt`、`include/beginner_tutorials`、`src` 四项，依赖写的是 roscpp、rospy、std_msgs：

![](images/22_创建beginner_tutorials功能包.png)

#### 8. 编写并运行自己的 ROS 节点

在包下面建 `scripts` 目录，写一个最小节点，加可执行权限后运行：

```bash
mkdir ~/catkin_ws/src/beginner_tutorials/scripts
nano  ~/catkin_ws/src/beginner_tutorials/scripts/hello_ros.py
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/hello_ros.py
rosrun beginner_tutorials hello_ros.py
```

脚本作用是初始化节点并输出一条日志，运行后终端打印 `Hello ROS!`：

![](images/23_hello_ros运行.png)

#### 9. 让乌龟画圆，并手动发布速度指令

在 `scripts` 下再写一个画圆的节点，用 `geometry_msgs/Twist` 持续给 `/turtle1/cmd_vel` 发消息——线速度给一个固定值，同时给一个固定的角速度，合起来就是画圆：

```bash
nano ~/catkin_ws/src/beginner_tutorials/scripts/draw_circle.py
chmod +x ~/catkin_ws/src/beginner_tutorials/scripts/draw_circle.py
cd ~/catkin_ws
catkin_make
source ~/catkin_ws/devel/setup.bash
rosrun beginner_tutorials draw_circle.py
```

小乌龟在窗口里绕出一个完整的圆。之后用 `rostopic` 查看话题结构，并尝试不改脚本、直接在命令行发消息：

```bash
rostopic list
rostopic info /turtle1/cmd_vel
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

`rostopic list` 列出 `/rosout`、`/rosout_agg`、`/turtle1/cmd_vel`、`/turtle1/color_sensor`、`/turtle1/pose`；`rostopic info /turtle1/cmd_vel` 显示消息类型是 `geometry_msgs/Twist`，订阅者是 `/turtlesim`；`rostopic pub -r 2` 以 2 Hz 持续发布线速度 x=1.0、角速度全 0，乌龟就一直走直线（加 `-r` 让它重复发，否则发一次就停）：

![](images/24_draw_circle与rostopic.png)

#### 10. 两个 turtlesim 实例（命名空间）

用命名空间把两套 turtlesim 隔开，两边的节点和话题名字都带上 `/sim1`、`/sim2` 前缀，互不干扰。`rqt_graph` 里能清楚看到两组：`/sim1` 下的 `/sim1/turtlesim_node` 订阅 `/sim1/turtle1/cmd_vel`，`/sim2` 下的同理：

![](images/25_rqt_graph双turtlesim命名空间.png)

分别向两个命名空间发速度指令：

```bash
# 左边这只：只给线速度，走直线
rostopic pub -r 2 /sim1/turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'

# 右边这只：线速度 0.5 + 角速度 1.0，画圆
rostopic pub -r 2 /sim2/turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.0}}'
```

第一条指令下去，左边窗口的乌龟从中间往右走出一条直线，右边那只纹丝不动：

![](images/26_sim1直行.png)

第二条指令发给 `/sim2`，右边那只开始绕圈，左边保持不动（直线轨迹留在画面里）：

![](images/27_sim2画圆.png)

## 四、遇到的问题与解决方法

### 问题 1：rosdep 初始化 / 更新卡住

- **现象**：`rosdep init`、`rosdep update` 长时间没有反应，终端停在下载处。
- **原因分析**：默认仓库和索引地址都在 `raw.githubusercontent.com` 上，校园网下载很慢甚至不通。
- **解决**：把 rosdistro 仓库换成 Gitee 上的镜像，并把 `ROSDISTRO_INDEX_URL` 指向 `https://mirrors.ustc.edu.cn/rosdistro/index-v4.yaml`，写进 `~/.bashrc` 后 `source` 一下，再执行 `rosdep update` 就能正常拉取各个版本的 yaml。

### 问题 2：apt 安装 ROS 太慢

- **现象**：`apt update`、`apt install ros-noetic-desktop-full` 下载速度很低。
- **解决**：系统软件源换成国内镜像（`apt update` 输出里命中的是 `mirrors.bfsu.edu.cn`），ROS 包索引走 `packages.ros.org`，速度正常后 `desktop-full` 这套大依赖才装得下来。

### 问题 3：命令敲粘连，参数被当成文件名

- **现象**：`ls -l dir1grep "Linux"` 报 `ls: 无法访问 'dir1grep': 没有那个文件或目录`、`'Linux': 没有那个文件或目录`。
- **原因分析**：`dir1` 后面少了一个空格，shell 把 `dir1grep` 整体当成一个路径名。
- **解决**：把 `ls -l dir1` 和 `grep "Linux" .` 分成两条敲，注意命令和参数之间必须有空格。

### 问题 4：grep 对目录报"是一个目录"

- **现象**：`grep "Linux" .` 输出 `grep: .: 是一个目录`，没有结果。
- **原因分析**：`grep` 默认只搜文件内容，`.` 是目录，不加参数不会进去。
- **解决**：加 `-r` 递归搜索；需要行号再加 `-n`，合起来就是 `grep -rn "Linux" .`。

### 问题 5：turtlesim 启动失败 / 找不到包

- **原因分析**：环境里没有 `ros-noetic-turtlesim` 这个包，`rosrun` 找不到可执行文件。
- **解决**：`sudo apt install ros-noetic-turtlesim` 补装，装完再 `rosrun turtlesim turtlesim_node` 就正常出窗口了。

### 问题 6：新开终端里 rosrun 找不到自己的包

- **现象**：切到新终端执行 `rosrun beginner_tutorials hello_ros.py`，提示找不到包或节点。
- **原因分析**：新终端没有加载工作空间的环境，`ROS_PACKAGE_PATH` 里只有 `/opt/ros/noetic/share`。
- **解决**：先 `source ~/catkin_ws/devel/setup.bash`；为了省事，把这一句追加到 `~/.bashrc` 里，之后每次开终端自动生效。

### 问题 7：脚本无法直接运行

- **现象**：`rosrun` 执行自己写的 `.py` 时报权限不足，或者直接 `./hello_ros.py` 跑不起来。
- **原因分析**：新建的脚本默认没有可执行权限。
- **解决**：`chmod +x 脚本路径`，并在文件开头写 `#!/usr/bin/env python3`。

### 问题 8：把数字当命令敲进 shell

- **现象**：`python3 sum.py` 跑完之后，在提示符后面直接敲了 `4`，报 `4: 未找到命令`。
- **原因分析**：脚本的参数要在脚本运行过程中输入，脚本退出后 shell 收到的是"命令"。
- **解决**：重新执行 `python3 sum.py`，等出现"请输入第一个整数:"的提示再输入。

### 问题 9：cat 提示"没有那个文件或目录"

- **现象**：在 `~/Week2/task2/hello.py` 这个路径下执行 `cat hello.py`，报 `cat: hello.py: 没有那个文件或目录`。
- **原因分析**：当前所在的目录本身就叫 `hello.py`，里面再 `cat hello.py` 找的是目录里一个同名文件，此时还没有这个文件。
- **解决**：用 `ls` 确认当前目录内容，再用 `nano hello.py` 就地新建脚本，之后 `python3 hello.py` 正常运行。

## 五、总结与心得

这次 Week2 实验做完，掌握的东西大致是三块：

1. **Linux 命令**：能比较顺手地用 `mkdir`、`touch`、`echo >`、`mv`、`rm -r` 管理目录和文件，用 `ls -l` 从权限位判断是文件还是目录；会用 `grep -rn` 在目录里递归找关键字，会用 `ps aux | grep` 找进程、`kill` 结束进程，也会用 `apt` / `dpkg -l` 装包查包。也踩了几个典型坑：命令粘连、`grep` 不加 `-r`、`rm` 删目录要带 `-r`。
2. **Python**：能在 Ubuntu 里用 `nano` 写脚本、用 `python3` 运行，搞清楚 `input()` 读进来是字符串，算加法之前要用 `int()` 转。
3. **ROS 入门**：理解了 `roscore` 起的 master + rosout 是什么，`rosnode list` 看节点，`rqt_graph` 看节点和话题的连接关系；知道了工作空间 `~/catkin_ws` 里 `src` 放源码、`build` 和 `devel` 是编译产物；会用 `catkin_create_pkg` 建包、在 `scripts` 里写节点、`chmod +x` 后 `rosrun` 运行；会用 `rostopic list/info/pub` 查看和手动发布消息，也理解了"线速度 + 角速度"组合起来就是画圆；最后用命名空间把两个 turtlesim 隔开，分别发指令互不影响。

**不足与后续改进**：

- 这次两个 turtlesim 是用带命名空间的方式起的，用 `launch` 文件把 `turtlesim_node`、`teleop`、自己的脚本一次性拉起来还没自己完整写过，后面要补上 `roslaunch` 和 `.launch` 文件写法；
- 现在对话题（topic）只做到"会用"，消息类型、发布/订阅的底层机制、`geometry_msgs/Twist` 里每个字段的含义还没完全弄清；
- 服务（service）、参数服务器、TF 变换这些还没碰，下节课前先把 `rostopic echo`、`rosservice list` 这类调试命令练熟，再往后面学。