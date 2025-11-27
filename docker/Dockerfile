# 多阶段构建 - 构建阶段
FROM ghcr.nju.edu.cn/astral-sh/uv:python3.12-bookworm-slim AS builder

# 设置环境变量
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# 创建工作目录
WORKDIR /app

# 复制依赖文件
COPY pyproject.toml uv.lock ./

# 创建虚拟环境并安装依赖
RUN uv sync --frozen --no-install-project -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制项目代码
COPY qwen3_asr_toolkit/ ./qwen3_asr_toolkit/
COPY setup.py ./

# 安装项目包
RUN uv sync --frozen -i https://pypi.tuna.tsinghua.edu.cn/simple

# 运行时阶段
FROM python:3.12-slim-bookworm

# 创建非root用户（安全最佳实践）
RUN groupadd -r appuser && useradd -r -g appuser appuser

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/*

# 创建应用目录
WORKDIR /app

# 从构建阶段复制虚拟环境
COPY --from=builder /app/.venv /app/.venv

# 复制应用代码
COPY --from=builder /app/qwen3_asr_toolkit ./qwen3_asr_toolkit

# 创建临时目录并设置权限
RUN mkdir -p /tmp/qwen3-asr-cache && \
    chown -R appuser:appuser /app /tmp/qwen3-asr-cache

# 切换到非root用户
USER appuser

# 设置环境变量
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV TMPDIR=/tmp/qwen3-asr-cache
ENV PYTHONPATH=/app

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=5)" || exit 1

# 暴露端口
EXPOSE 8000

# 运行命令
CMD ["python", "-m", "uvicorn", "qwen3_asr_toolkit.server:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]