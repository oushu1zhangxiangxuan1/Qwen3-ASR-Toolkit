# 简化构建 - 单阶段构建
FROM python:3.12-slim-bookworm

# 设置环境变量
ENV PYTHONUNBUFFERED=1

# 更新 Debian 源列表（使用阿里云镜像）
RUN echo "deb https://mirrors.aliyun.com/debian/ bookworm main non-free contrib" > /etc/apt/sources.list && \
    echo "deb-src https://mirrors.aliyun.com/debian/ bookworm main non-free contrib" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian-security/ bookworm-security main" >> /etc/apt/sources.list && \
    echo "deb-src https://mirrors.aliyun.com/debian-security/ bookworm-security main" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian/ bookworm-updates main non-free contrib" >> /etc/apt/sources.list && \
    echo "deb-src https://mirrors.aliyun.com/debian/ bookworm-updates main non-free contrib" >> /etc/apt/sources.list

# 安装系统依赖
# RUN add-apt-repository ppa:ubuntuhandbook1/ffmpeg7 -y
RUN apt-get update
RUN apt-get install -y --no-install-recommends ffmpeg
RUN apt-get install -y --no-install-recommends curl
# RUN apt-get clean
# RUN rm -rf /var/lib/apt/lists/* /var/cache/apt/*

# 创建工作目录
WORKDIR /app

# 复制项目文件
COPY ../requirements.txt ./

# 安装 Python 依赖（使用清华镜像源）
# RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir -r requirements.txt
RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
# RUN pip install -e .
# 创建临时目录
RUN mkdir -p /tmp/asr-cache

# 设置环境变量
ENV TMPDIR=/tmp/asr-cache
ENV PYTHONPATH=/app

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=5)" || exit 1

# 暴露端口
EXPOSE 8000

# 运行命令
CMD ["python", "qwen3_asr_toolkit/server.py"]