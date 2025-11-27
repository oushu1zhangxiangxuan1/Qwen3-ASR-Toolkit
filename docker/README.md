# ASR Toolkit Docker 容器化方案

## 🎯 优化概述

本方案对 ASR Toolkit 的 Docker 容器化进行了全面优化，包括：

- ✅ **多阶段构建**：减小镜像体积，提升构建效率
- ✅ **uv 包管理器**：替代 pip，更快的依赖安装
- ✅ **安全增强**：非 root 用户运行，安全头配置
- ✅ **性能优化**：缓存策略、压缩、连接池优化
- ✅ **监控集成**：Prometheus 指标收集，健康检查
- ✅ **灵活部署**：支持多种环境配置
- ✅ **自动化脚本**：一键部署、验证、清理

## 📁 文件结构

```
docker/
├── Dockerfile              # 优化的多阶段构建文件
├── docker-compose.yml      # 完整的容器编排配置
├── nginx.conf             # 高性能 Nginx 配置
├── prometheus.yml         # 监控配置
├── .env.example          # 环境变量示例
├── deploy.sh             # 部署脚本
├── validate.sh           # 配置验证脚本
└── README.md             # 本文档
```

## 🚀 快速开始

### 1. 环境要求

- Docker ≥ 20.10
- Docker Compose ≥ 1.29
- 4GB+ 可用内存
- 10GB+ 磁盘空间

### 2. 配置验证

```bash
cd docker
./validate.sh
```

### 3. 部署服务

```bash
# 开发环境（包含 Redis）
./deploy.sh deploy development

# 生产环境（包含 Nginx 和监控）
./deploy.sh deploy production

# 完整环境（所有服务）
./deploy.sh deploy full
```

### 4. 服务管理

```bash
# 启动服务
./deploy.sh start

# 停止服务
./deploy.sh stop

# 重启服务
./deploy.sh restart

# 查看日志
./deploy.sh logs

# 清理资源
./deploy.sh cleanup
```

## 🔧 配置说明

### 环境变量

复制 `.env.example` 为 `.env` 并修改：

```bash
cp docker/.env.example docker/.env
```

关键配置项：

- `DASHSCOPE_API_KEY`: DashScope API 密钥
- `JASR_API_KEY`: JASR API 密钥
- `LOG_LEVEL`: 日志级别（DEBUG/INFO/WARNING/ERROR）
- `MAX_WORKERS`: 工作进程数
- `TIMEOUT`: 请求超时时间

### 端口映射

| 服务 | 端口 | 说明 |
|------|------|------|
| ASR API | 8000 | 主要 API 服务 |
| Nginx HTTP | 80 | HTTP 反向代理 |
| Nginx HTTPS | 443 | HTTPS 反向代理 |
| Prometheus | 9090 | 监控指标 |
| Redis | 6379 | 缓存服务（可选） |

## 🛡️ 安全特性

### Dockerfile 安全优化

- **非 root 用户**：应用以专用用户运行
- **最小基础镜像**：使用 slim 镜像减少攻击面
- **多阶段构建**：构建工具和依赖不进入生产镜像
- **健康检查**：内置健康检查机制

### Nginx 安全配置

- **HTTPS 强制**：HTTP 自动重定向到 HTTPS
- **安全头**：X-Frame-Options、X-Content-Type-Options 等
- **SSL/TLS 优化**：仅支持 TLS 1.2+，强加密算法
- **隐藏版本信息**：防止信息泄露
- **请求限制**：防止 DDoS 攻击

### 网络安全

- **专用网络**：容器间使用隔离网络
- **最小权限**：仅开放必要端口
- **资源限制**：CPU 和内存使用限制

## 📊 性能优化

### 镜像优化

- **多阶段构建**：最终镜像仅包含运行所需文件
- **层缓存优化**：频繁变化的文件放在最后
- **依赖缓存**：uv.lock 确保依赖版本一致性

### 运行时优化

- **连接池**：Nginx 上游连接池复用
- **压缩**：Gzip 压缩减少传输数据量
- **缓存**：浏览器缓存和代理缓存
- **超时设置**：合理的超时配置防止资源泄露

### 资源管理

- **内存限制**：防止内存泄露影响系统
- **CPU 限制**：公平分配计算资源
- **日志轮转**：防止日志文件过大

## 📈 监控与日志

### 健康检查

- **应用级**：HTTP 健康检查端点
- **容器级**：Docker 健康检查机制
- **服务级**：依赖服务状态检查

### 监控指标

- **系统指标**：CPU、内存、磁盘、网络
- **应用指标**：请求量、响应时间、错误率
- **业务指标**：API 调用统计

### 日志管理

- **结构化日志**：JSON 格式便于分析
- **日志分级**：DEBUG、INFO、WARNING、ERROR
- **日志轮转**：自动清理旧日志
- **集中收集**：所有服务日志统一管理

## 🔄 部署策略

### 开发环境

```bash
./deploy.sh deploy development
```

包含：
- ASR API 服务
- Redis 缓存
- 简化配置，便于调试

### 生产环境

```bash
./deploy.sh deploy production
```

包含：
- ASR API 服务
- Nginx 反向代理
- Prometheus 监控
- SSL/TLS 加密
- 完整安全配置

### 完整环境

```bash
./deploy.sh deploy full
```

包含所有服务，适用于演示或完整功能测试。

## 🐛 故障排查

### 常见问题

1. **端口冲突**
   ```bash
   # 检查端口占用
   netstat -tuln | grep :8000
   ```

2. **内存不足**
   ```bash
   # 检查系统内存
   free -h
   ```

3. **镜像构建失败**
   ```bash
   # 查看构建日志
   docker-compose build --no-cache
   ```

4. **服务启动失败**
   ```bash
   # 查看服务日志
   ./deploy.sh logs
   ```

### 调试模式

```bash
# 启动调试模式
docker-compose up  # 不后台运行，直接查看输出
```

## 🔍 验证与测试

### 配置验证

```bash
./validate.sh
```

自动检查：
- Docker 环境
- 配置文件语法
- 端口可用性
- 系统资源
- 网络配置
- 安全设置

### API 测试

```bash
# 健康检查
curl http://localhost:8000/health

# API 测试
curl -X POST http://localhost:8000/transcribe \
  -H "Content-Type: multipart/form-data" \
  -F "audio=@test.mp3"
```

## 📚 最佳实践

### 镜像构建

1. **使用多阶段构建**减小镜像体积
2. **合理利用缓存**加速构建过程
3. **最小化基础镜像**减少攻击面
4. **定期更新基础镜像**获取安全补丁

### 容器运行

1. **非 root 用户运行**提高安全性
2. **资源限制**防止资源滥用
3. **健康检查**确保服务可用性
4. **日志管理**便于问题排查

### 网络配置

1. **使用专用网络**隔离服务
2. **最小化端口暴露**减少攻击面
3. **SSL/TLS 加密**保护数据传输
4. **负载均衡**提高可用性

## 🔧 扩展功能

### 自定义配置

- 修改 `docker-compose.yml` 添加新服务
- 更新 `nginx.conf` 配置反向代理规则
- 扩展 `prometheus.yml` 添加监控目标

### 集成 CI/CD

- GitHub Actions 自动构建镜像
- Docker Hub 自动部署
- Kubernetes 集群部署

### 性能调优

- 调整 JVM 参数（如果使用 Java）
- 优化 Nginx worker 进程数
- 配置 Redis 缓存策略

## 📞 支持

如遇到问题，请：

1. 查看服务日志：`./deploy.sh logs`
2. 运行验证脚本：`./validate.sh`
3. 检查配置文件语法
4. 确保系统资源充足

## 📝 版本历史

- v2.0.0: 全面优化，添加多阶段构建、安全增强、监控集成
- v1.0.0: 初始版本，基础容器化功能