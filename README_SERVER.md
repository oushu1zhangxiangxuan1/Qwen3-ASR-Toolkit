# ASR API 服务

基于 FastAPI 的 ASR 音频转文字 API 服务。

- 音频文件限制: 小于40min 且 小于600M

## 功能特性

- 🚀 FastAPI 高性能 Web 服务
- 📁 支持文件上传和 URL 音频处理
- 🔄 并行处理和多线程支持
- 📝 返回 TXT 文本和 SRT 字幕格式
- 🔧 可配置的 ASR 服务参数
- 🐳 Docker 容器化支持
- 🏥 健康检查和监控接口

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置文件

服务支持通过 `.env` 文件或环境变量进行配置。创建 `.env` 文件：

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑配置文件
vim .env
```

或者直接设置环境变量：

```bash
# JASR 服务配置（默认）
export JASR_API_URL="your_jasr_api_url"
export JASR_API_KEY="your_jasr_api_key"

# 或者 Qwen 服务配置
export DASHSCOPE_API_KEY="your_dashscope_api_key"
```

### 3. 启动服务

```bash
# 直接运行
python asr_toolkit/server.py

# 或使用 uvicorn
uvicorn asr_toolkit.server:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 使用 Docker

```bash
# 构建镜像
docker build -t asr-api .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e JASR_API_URL="your_jasr_api_url" \
  -e JASR_API_KEY="your_jasr_api_key" \
  --name asr-service \
  asr-api

# 或使用 Docker Compose
docker-compose up -d
```

## API 接口

### 1. 健康检查

```http
GET /health
```

响应：
```json
{
  "status": "healthy",
  "timestamp": "2025-11-26T15:30:00"
}
```

### 2. 获取配置

```http
GET /config
```

响应：
```json
{
  "context": "",
  "num_threads": 4,
  "service_type": "jasr",
  "vad_segment_threshold": 120,
  "tmp_dir": "/tmp/asr-cache"
}
```

### 3. 更新配置

```http
POST /config
Content-Type: application/json

{
  "num_threads": 8,
  "context": "音频转录上下文",
  "service_type": "jasr"
}
```

### 4. 文件上传转录

```http
POST /asr
Content-Type: multipart/form-data

file: 音频文件
context: 可选的转录上下文
```

响应：
```json
{
  "txt": "转录的文本内容...",
  "srt": "SRT字幕格式内容..."
}
```

### 5. URL 音频转录

```http
POST /asr/url
Content-Type: application/x-www-form-urlencoded

url: 音频文件URL
context: 可选的转录上下文
```

响应：
```json
{
  "txt": "转录的文本内容...",
  "srt": "SRT字幕格式内容..."
}
```

## 支持的音频格式

- WAV
- MP3
- MP4
- M4A
- FLAC
- OGG
- AAC

## 配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| context | string | "" | 转录上下文内容 |
| num_threads | integer | 4 | 并行处理线程数 |
| vad_segment_threshold | integer | 120 | VAD分段阈值（秒） |
| service_type | string | "jasr" | ASR服务类型（"jasr"或"qwen"） |
| tmp_dir | string | "~/asr-cache" | 临时文件目录 |
| jasr_api_url | string | null | JASR API地址 |
| jasr_api_key | string | null | JASR API密钥 |
| dashscope_api_key | string | null | DashScope API密钥 |

## Docker 部署

### 基础部署

```bash
docker-compose up -d
```

### 带 Nginx 的部署

```bash
docker-compose --profile with-nginx up -d
```

### 环境变量配置

创建 `.env` 文件：

```env
JASR_API_URL=your_jasr_api_url
JASR_API_KEY=your_jasr_api_key
DASHSCOPE_API_KEY=your_dashscope_api_key
```

## 测试

运行测试脚本：

```bash
# 安装测试依赖
pip install requests

# 运行测试
python test_server.py

# 使用自定义音频URL测试
export TEST_AUDIO_URL="https://example.com/audio.wav"
python test_server.py
```

## 性能优化

- 调整 `num_threads` 参数以优化并行处理
- 使用合适的 `vad_segment_threshold` 平衡准确性和性能
- 配置合理的内存限制和CPU资源
- 使用 Nginx 作为反向代理提高并发能力

## 监控和日志

- 健康检查端点：`/health`
- 服务会自动清理临时文件
- 支持 Docker 健康检查
- 可通过环境变量配置日志级别

## 故障排除

### 常见问题

1. **服务启动失败**
   - 检查端口 8000 是否被占用
   - 验证环境变量配置是否正确
   - 查看控制台错误日志

2. **音频处理失败**
   - 确认音频文件格式是否支持
   - 检查 API 密钥是否正确配置
   - 验证网络连接是否正常

3. **内存不足**
   - 调整 Docker 内存限制
   - 减小 `num_threads` 参数
   - 优化 `vad_segment_threshold` 设置

## 更新日志

### v1.0.0
- 初始版本发布
- 支持文件上传和URL处理
- Docker容器化支持
- FastAPI高性能服务