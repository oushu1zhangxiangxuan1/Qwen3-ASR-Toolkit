FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    ffmpeg \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt
# TODO: 这里改为uv sync?

# 复制应用代码
COPY qwen3_asr_toolkit/ ./qwen3_asr_toolkit/
COPY setup.py .

# 安装包
RUN pip install -e .

# 创建临时目录
RUN mkdir -p /tmp/qwen3-asr-cache

# 暴露端口
EXPOSE 8000

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV TMPDIR=/tmp/qwen3-asr-cache

# 运行命令
CMD ["python", "-m", "uvicorn", "qwen3_asr_toolkit.server:app", "--host", "0.0.0.0", "--port", "8000"]