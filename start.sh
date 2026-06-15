#!/bin/bash
# 全景复盘系统 - 一键启动脚本
# 使用方式: ./start.sh [start|stop|restart|status]

set -e

# 配置
PROJECT_DIR="/opt/panorama-review"
FRONTEND_PORT="18888"
BACKEND_PORT="18889"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 显示状态
show_status() {
    echo ""
    echo "=========================================="
    echo " 全景复盘系统 - 服务状态"
    echo "=========================================="
    
    # 检查 MongoDB
    if systemctl is-active --quiet mongod; then
        echo -e "MongoDB:          ${GREEN}运行中${NC}"
    else
        echo -e "MongoDB:          ${RED}未运行${NC}"
    fi
    
    # 检查后端服务
    if systemctl is-active --quiet panorama-backend; then
        echo -e "后端服务:        ${GREEN}运行中${NC} (端口: ${BACKEND_PORT})"
    else
        echo -e "后端服务:        ${RED}未运行${NC}"
    fi
    
    # 检查前端服务
    if systemctl is-active --quiet panorama-frontend; then
        echo -e "前端服务:        ${GREEN}运行中${NC} (端口: ${FRONTEND_PORT})"
    else
        echo -e "前端服务:        ${RED}未运行${NC}"
    fi
    
    echo ""
    echo "访问地址:"
    echo "  前端页面: http://localhost:${FRONTEND_PORT}"
    echo "  后端API: http://localhost:${FRONTEND_PORT}/api"
}

# 启动服务
start_services() {
    echo ""
    echo "=========================================="
    echo " 全景复盘系统 - 启动服务"
    echo "=========================================="
    
    # 启动 MongoDB
    echo ""
    echo "[1/3] 启动 MongoDB..."
    systemctl start mongod
    sleep 2
    
    # 启动后端服务
    echo ""
    echo "[2/3] 启动后端服务..."
    cd $PROJECT_DIR/backend
    source venv/bin/activate
    python app.py &
    BACKEND_PID=$!
    echo $BACKEND_PID > /tmp/panorama-backend.pid
    sleep 3
    
    # 启动前端服务
    echo ""
    echo "[3/3] 启动前端服务..."
    cd $PROJECT_DIR/frontend
    node server.js &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > /tmp/panorama-frontend.pid
    sleep 2
    
    echo ""
    echo -e "${GREEN}✓ 所有服务启动完成！${NC}"
    show_status
}

# 停止服务
stop_services() {
    echo ""
    echo "=========================================="
    echo " 全景复盘系统 - 停止服务"
    echo "=========================================="
    
    # 停止前端服务
    echo ""
    echo "[1/3] 停止前端服务..."
    if [ -f /tmp/panorama-frontend.pid ]; then
        kill -TERM $(cat /tmp/panorama-frontend.pid) 2>/dev/null || true
        rm -f /tmp/panorama-frontend.pid
    fi
    
    # 停止后端服务
    echo ""
    echo "[2/3] 停止后端服务..."
    if [ -f /tmp/panorama-backend.pid ]; then
        kill -TERM $(cat /tmp/panorama-backend.pid) 2>/dev/null || true
        rm -f /tmp/panorama-backend.pid
    fi
    
    # 停止 MongoDB
    echo ""
    echo "[3/3] 停止 MongoDB..."
    systemctl stop mongod
    
    echo ""
    echo -e "${GREEN}✓ 所有服务已停止${NC}"
}

# 重启服务
restart_services() {
    stop_services
    sleep 2
    start_services
}

# 主逻辑
case "$1" in
    start)
        start_services
        ;;
    stop)
        stop_services
        ;;
    restart)
        restart_services
        ;;
    status)
        show_status
        ;;
    *)
        echo "使用方法: $0 [start|stop|restart|status]"
        echo ""
        echo "选项:"
        echo "  start    - 启动所有服务"
        echo "  stop     - 停止所有服务"
        echo "  restart  - 重启所有服务"
        echo "  status   - 查看服务状态"
        exit 1
        ;;
esac
