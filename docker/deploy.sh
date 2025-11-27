#!/bin/bash

# ASR Toolkit Docker 部署脚本
# 使用方法: ./deploy.sh [环境] [选项]

set -e

# 默认配置
ENVIRONMENT=${1:-production}
COMPOSE_FILE="docker-compose.yml"
PROFILES=""

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 未安装，请先安装 $1"
        exit 1
    fi
}

# 检查环境
check_environment() {
    log_info "检查环境..."
    
    check_command docker
    
    # 检查 Docker 是否运行
    if ! docker info &> /dev/null; then
        log_error "Docker 服务未运行，请启动 Docker 服务"
        exit 1
    fi
    
    log_success "环境检查通过"
}

# 创建必要目录
create_directories() {
    log_info "创建必要目录..."
    
    mkdir -p logs
    mkdir -p tmp
    mkdir -p config
    
    log_success "目录创建完成"
}

# 检查配置文件
check_config_files() {
    log_info "检查配置文件..."
    
    if [ ! -f ".env" ]; then
        log_warning ".env 文件不存在，将使用默认配置"
        cp .env.example .env
        log_info "已创建 .env 文件，请根据需要修改配置"
    fi
    
    log_success "配置文件检查完成"
}


# 拉取镜像
pull_images() {
    log_info "拉取 Docker 镜像..."
    
    docker compose -f $COMPOSE_FILE pull
    
    log_success "镜像拉取完成"
}

# 构建镜像
build_images() {
    log_info "构建 Docker 镜像..."
    
    docker compose -f $COMPOSE_FILE build --no-cache
    
    log_success "镜像构建完成"
}

# 启动服务
start_services() {
    log_info "启动服务..."
    
    docker compose -f $COMPOSE_FILE up -d
    
    log_success "服务启动完成"
}

# 检查服务状态
check_services() {
    log_info "检查服务状态..."
    
    sleep 10
    
    # 检查主服务
    if docker compose -f $COMPOSE_FILE ps | grep -q "Up.*asr-service"; then
        log_success "ASR API 服务运行正常"
    else
        log_error "ASR API 服务未正常运行"
        show_logs
        exit 1
    fi
    
    # 检查健康检查
    if curl -f http://localhost:8000/health &> /dev/null; then
        log_success "健康检查通过"
    else
        log_warning "健康检查失败，请检查服务状态"
    fi
}

# 显示日志
show_logs() {
    log_info "显示服务日志（最近 50 行）..."
    
    docker compose -f $COMPOSE_FILE logs --tail=50
}

# 停止服务
stop_services() {
    log_info "停止服务..."
    
    docker compose -f $COMPOSE_FILE down
    
    log_success "服务已停止"
}

# 清理资源
cleanup() {
    log_info "清理资源..."
    
    docker compose -f $COMPOSE_FILE down -v --remove-orphans
    docker system prune -f
    
    log_success "资源清理完成"
}

# 显示帮助
show_help() {
    echo "ASR Toolkit Docker 部署脚本"
    echo
    echo "使用方法: $0 [命令] [环境]"
    echo
    echo "命令:"
    echo "  deploy    部署服务（默认）"
    echo "  start     启动服务"
    echo "  stop      停止服务"
    echo "  restart   重启服务"
    echo "  logs      查看日志"
    echo "  cleanup   清理资源"
    echo "  help      显示帮助"
    echo
    echo "环境:"
    echo "  development  开发环境"
    echo "  production   生产环境"
    echo "  full         完整环境"
    echo
    echo "示例:"
    echo "  $0 deploy production"
    echo "  $0 start development"
    echo "  $0 logs"
}

# 主函数
main() {
    case "${1:-deploy}" in
        "deploy")
            check_environment
            create_directories
            check_config_files
            build_images
            start_services
            check_services
            ;;
        "start")
            start_services
            check_services
            ;;
        "stop")
            stop_services
            ;;
        "restart")
            stop_services
            start_services
            check_services
            ;;
        "logs")
            show_logs
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"