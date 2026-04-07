# Docker 学习笔记

## 第一步：理解核心概念
Docker 解决了“在我机器上能跑，服务器上就报错”的尴尬:
1. 环境隔离：你可以在容器 A 里装 CUDA 11.8，容器 B 里装 CUDA 12.1，它们互不干扰，完全不需要在物理机上折腾环境变量。
2. 极致复现：你把你的代码、PyTorch 版本、甚至特定的 Linux 库打包成镜像，发给别人，他们 100% 能够一键运行出同样的结果。
3. 快速部署：在多 GPU 训练时，你可以通过 Docker 快速启动多个环境，而不是手动配置每一台机器.

为了接下来的操作，请记住这三个词的关系：
* 镜像 (Image) —— “菜谱”：只读的，定义了环境里有什么。
* 容器 (Container) —— “做出来的菜”：镜像运行后的实例，是动态的，你可以进入容器里写代码、跑程序。
* 仓库 (Registry) —— “美食广场”：存放成千上万种镜像的地方（如 Docker Hub）。


## 第二步：安装与环境准备
安装完成后，检查：
```bash
docker --version
```
返回诸如 `Docker version 27.3.1, build ce12230` 的输出说明安装成功。
运行 Hello World(这是 Docker 官方提供的最小镜像，用来测试整个链路是否通畅):
```bash
docker run hello-world
```
如果看到 "Hello from Docker!" 的字样，恭喜你，你的 Docker 引擎已经成功运转起来了！

如果你打算用 Docker 运行 PyTorch、TensorFlow 等需要用到 NVIDIA 显卡的程序，除了安装 Docker，你还需要安装 NVIDIA Container Toolkit。

它像一个桥梁，让容器内的程序能够穿透隔离层，直接访问宿主机的 GPU 硬件。在终端输入：
安装完成后，检查：
```bash
docker run --rm --gpus all nvidia/cuda:12.0.0-base-ubuntu22.04 nvidia-smi
```
如果成功：你会看到类似 nvidia-smi 的表格，显示显卡型号、驱动版本等。
既然跑通了，我们就顺便理解一下你刚才输入的这一长串命令代表什么：
* docker run: 启动容器。
* --rm: 阅后即焚。容器运行完退出后，自动删除容器文件，保持电脑整洁（初学者测试命令时非常有用的参数）。
* --gpus all: 告诉 Docker，把宿主机所有的 GPU 都分给这个容器用。
* nvidia/cuda:12.0.0...: 镜像的名字。
* nvidia-smi: 容器启动后要执行的指令。


## 第三步：跑起你的第一个容器
之前你运行 nvidia-smi 时，容器跑完命令就自动退出了。如果你想进去装个软件、写段代码，需要用到两个核心参数：-i (interactive，交互式) 和 -t (tty，终端)。


在终端输入：
```bash
docker run -it --gpus all ubuntu:22.04 /bin/bash
```
现在就在容器内部了。 这是一台纯净的、与宿主机隔离的 Ubuntu 系统：
```bash
Unable to find image 'ubuntu:22.04' locally
22.04: Pulling from library/ubuntu
de47083ed7d7: Pull complete 
Digest: sha256:eb29ed27b0821dca09c2e28b39135e185fc1302036427d5f4d70a41ce8fd7659
Status: Downloaded newer image for ubuntu:22.04
root@4c6d4c77b468:/# 
```
你可以试着输入这些命令，看看它和你的宿主机有什么区别：
1. `cat /etc/os-release` ：查看当前容器的操作系统版本。
2. `ls /` ：看看容器的根目录。
3. `apt update && apt install -y python3` ：在容器里安装一个 Python（这不会影响你宿主机的环境）。

输入 `exit` 或按 Ctrl + D 回到宿主机。

### 后台运行
有时候，我们不希望一直盯着黑框框，而是希望容器在后台默默工作（比如跑一个 Web 网站或者一个耗时很长的训练脚本）。这时需要用到 -d (detached，分离模式)
我们用一个网页服务器 Nginx 来做实验：
```bash
docker run -d --name my-web -p 8080:80 nginx
```
这里的关键参数：
* -d：后台运行，运行后它会返回一个长长的容器 ID。
* --name my-web：给容器起个名字，方便以后管理。
* -p 8080:80：端口映射（宿主机端口:容器内端口）。它把容器里的 80 端口（网站默认端口）映射到了你电脑的 8080 端口。
打开浏览器，输入 localhost:8080。如果你看到 "Welcome to nginx!"，说明你的第一个后台容器运行成功了！


### 管理容器
现在你手里有两个容器：一个是刚才退出的 Ubuntu，一个是正在后台跑的 Nginx。我们需要学会管理它们。

查看状态：
* `docker ps`：查看当前正在运行的容器。
* `docker ps -a`：查看所有容器（包括已经停止的）。

再次进入正在运行的容器：如果你想去改一下 Nginx 的配置，不需要重新开一个容器，而是“钻进”那个正在跑的容器：
```bash
docker run -d --name my-web -p 8080:80 nginx
```
清理战场:
* docker stop my-web：停止容器。
* docker rm my-web：删除容器（容器停止后，如果不删除，它会一直占用你的磁盘空间）。

### 配置脚本和环境
假设你有一个文件夹 my_project，里面有两个文件：

`app.py`（你的代码）：

```Python
import torch
print(f"CUDA 是否可用: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"正在使用的显卡: {torch.cuda.get_device_name(0)}")
```
`requirements.txt`（依赖列表）：

```Dockerfile
numpy
# pytorch 我们会直接用基础镜像里的，不需要重复安装
```
在同一个目录下创建一个名为 `Dockerfile` 的文件（没有任何后缀名），内容如下：
```Plaintext
# 1. 指定基础镜像：直接从官方已经配置好 CUDA 的 PyTorch 镜像开始
FROM pytorch/pytorch:2.1.0-cuda12.1-cudnn8-runtime

# 2. 设置容器内部的工作目录（相当于在容器里执行 mkdir /app && cd /app）
WORKDIR /app

# 3. 将你电脑当前目录下的所有文件复制到容器的 /app 目录下
COPY . .

# 4. 安装 Python 依赖库
RUN pip install --no-cache-dir -r requirements.txt

# 5. 设置容器启动时默认执行的命令
CMD ["python", "app.py"]
```
现在，打开你电脑上的终端，进入这个 my_project 目录，执行以下指令：
```bash
docker build -t my-ai-app:v1.0 .
```
* build：告诉 Docker 开始构建。
* -t my-ai-app:v1.0：给你的镜像起个名字（tag），格式是 名字:版本号。
* .：非常重要！代表“在当前目录下找 Dockerfile”。
显示：
```bash
docker build -t my-ai-app:v1.0 .
```

镜像构建完成后，它就永久保存在你本地的“仓库”里了。你可以随时运行它：
```bash
docker run --rm --gpus all my-ai-app:v1.0
```
你会看到容器启动，打印出你的 RTX 4080 信息，然后退出：