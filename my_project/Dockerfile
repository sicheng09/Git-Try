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