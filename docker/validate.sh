#!/bin/bash

# ASR Toolkit Docker 配置验证脚本
# 验证 Docker 配置是否正确

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查 Docker 安装
check_docker() {
    log_info "检查 Docker 安装..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装"
        return 1
    fi
    
    if ! docker info &> /dev/null; then
        log_error "Docker 服务未运行"
        return 1
    fi
    
    log_success "Docker 检查通过"
    return 0
}


# 验证 Dockerfile
validate_dockerfile() {
    log_info "验证 Dockerfile..."
    
    if [ ! -f "Dockerfile" ]; then
        log_error "Dockerfile 不存在"
        return 1
    fi
    
    # 检查 Dockerfile 语法（使用父目录作为构建上下文）
    if ! docker build -f Dockerfile --target builder -t asr-test:builder .. &> /dev/null; then
        log_error "Dockerfile 语法验证失败"
        return 1
    fi
    
    log_success "Dockerfile 验证通过"
    return 0
}

# 验证 Docker Compose 文件
validate_compose() {
    log_info "验证 Docker Compose 文件..."
    
    if [ ! -f "docker-compose.yml" ]; then
        log_error "docker-compose.yml 不存在"
        return 1
    fi
    
    # 验证 YAML 语法
    if ! docker compose config &> /dev/null; then
        log_error "docker-compose.yml 语法验证失败"
        return 1
    fi
    
    log_success "Docker Compose 文件验证通过"
    return 0
}


# 验证环境变量文件
validate_env() {
    log_info "验证环境变量文件..."
    
    if [ ! -f ".env.example" ]; then
        log_error ".env.example 不存在"
        return 1
    fi
    
    # 检查必需的环境变量
    local required_vars=(
        "LOG_LEVEL"
        "MAX_WORKERS"
        "TIMEOUT"
        "APP_PORT"
    )
    
    for var in "${required_vars[@]}"; do
        if ! grep -q "^$var=" .env.example; then
            log_error "缺少必需的环境变量: $var"
            return 1
        fi
    done
    
    log_success "环境变量文件验证通过"
    return 0
}

# 验证项目结构
validate_project_structure() {
    log_info "验证项目结构..."
    
    local required_files=(
        "../pyproject.toml"
        "../uv.lock"
        "../qwen3_asr_toolkit/__init__.py"
    )
    
    for file in "${required_files[@]}"; do
        if [ ! -f "$file" ]; then
            log_error "缺少必需文件: $file"
            return 1
        fi
    done
    
    log_success "项目结构验证通过"
    return 0
}

# 验证端口可用性
validate_ports() {
    log_info "验证端口可用性..."
    
    local ports=(8000)
    
    for port in "${ports[@]}"; do
        if netstat -tuln 2>/dev/null | grep -q ":$port "; then
            log_warning "端口 $port 已被占用"
        fi
    done
    
    log_success "端口验证完成"
    return 0
}

# 检查系统资源
check_system_resources() {
    log_info "检查系统资源..."
    
    # 检查内存（兼容 macOS 和 Linux）
    if command -v free &> /dev/null; then
        local total_memory=$(free -m 2>/dev/null | awk 'NR==2{print $2}' || echo "0")
        if [ "$total_memory" -lt 2048 ] && [ "$total_memory" -gt 0 ]; then
            log_warning "系统内存小于 2GB，可能影响性能"
        fi
    else
        # macOS 使用 vm_stat
        local page_size=$(vm_stat | grep "page size" | awk '{print $8}')
        local free_pages=$(vm_stat | grep "Pages free" | awk '{print $3}' | sed 's/\.//')
        local total_memory_mb=$((free_pages * page_size / 1024 / 1024))
        log_info "系统内存: ${total_memory_mb}MB"
    fi
    
    # 检查磁盘空间
    local disk_usage=$(df -h . | awk 'NR==2{print $4}')
    log_info "可用磁盘空间: $disk_usage"
    
    log_success "系统资源检查完成"
    return 0
}

# 验证网络配置
validate_network() {
    log_info "验证网络配置..."
    
    # 检查 Docker 网络
    if docker network ls | grep -q "asr-network"; then
        log_info "Docker 网络已存在"
    else
        log_info "Docker 网络将在部署时创建"
    fi
    
    log_success "网络配置验证完成"
    return 0
}

# 性能测试
performance_test() {
    log_info "运行性能测试..."
    
    # 构建测试镜像（使用父目录作为构建上下文）
    if docker build -f Dockerfile -t asr-performance-test .. &> /dev/null; then
        log_success "性能测试镜像构建成功"
        
        # 运行容器进行测试
        if docker run --rm asr-performance-test python -c "
import sys
import time
start = time.time()
print('Python 启动时间:', time.time() - start)
print('Python 版本:', sys.version)
" &> /dev/null; then
            log_success "基础性能测试通过"
        else
            log_warning "基础性能测试失败"
        fi
        
        # 清理测试镜像
        docker rmi asr-performance-test &> /dev/null
    else
        log_warning "性能测试镜像构建失败，跳过性能测试"
        return 0  # 不将此作为失败条件
    fi
    
    return 0
}

# 生成验证报告
generate_report() {
    local total_checks=$1
    local passed_checks=$2
    local failed_checks=$3
    
    echo
    echo "====================================="
    echo "      Docker 配置验证报告"
    echo "====================================="
    echo "总检查项: $total_checks"
    echo "通过: $passed_checks"
    echo "失败: $failed_checks"
    echo
    
    if [ $failed_checks -eq 0 ]; then
        echo -e "${GREEN}✅ 所有检查通过，配置验证成功！${NC}"
        echo
        echo "建议下一步："
        echo "1. 复制环境变量文件: cp docker/.env.example docker/.env"
        echo "2. 根据需要修改配置"
        echo "3. 运行部署脚本: ./docker/deploy.sh"
    else
        echo -e "${RED}❌ 配置验证失败，请修复上述问题${NC}"
        echo
        echo "建议："
        echo "1. 检查失败的项目并修复"
        echo "2. 重新运行验证脚本"
        echo "3. 查看详细日志以获取更多信息"
    fi
    
    echo "====================================="
}

# 主函数
main() {
    echo "ASR Toolkit Docker 配置验证"
    echo "====================================="
    echo
    
    local total_checks=0
    local passed_checks=0
    local failed_checks=0
    
    # 检查列表
    local checks=(
        "check_docker"
        "check_docker_compose"
        "validate_dockerfile"
        "validate_compose"
        "validate_nginx"
        "validate_env"
        "validate_project_structure"
        "validate_ports"
        "check_system_resources"
        "validate_network"
        "performance_test"
    )
    
    # 执行检查
    for check in "${checks[@]}"; do
        total_checks=$((total_checks + 1))
        
        if $check; then
            passed_checks=$((passed_checks + 1))
        else
            failed_checks=$((failed_checks + 1))
        fi
        
        echo
    done
    
    # 生成报告
    generate_report $total_checks $passed_checks $failed_checks
    
    # 返回状态码
    return $failed_checks
}

# 运行主函数
main "$@"