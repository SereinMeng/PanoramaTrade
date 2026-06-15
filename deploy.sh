#!/bin/bash
# 全景复盘系统 - 一键部署脚本
# 使用方式: sudo bash deploy.sh

set -e

# 配置
PROJECT_DIR="/opt/panorama-review"
FRONTEND_PORT="80"
BACKEND_PORT="18889"

echo "=========================================="
echo " 全景复盘系统部署脚本"
echo "=========================================="

# 1. 安装依赖
echo ""
echo "[1/6] 安装系统依赖..."
apt update && apt install -y python3 python3-venv python3-dev nginx git curl nodejs npm mongodb-org

# 2. 创建项目目录
echo ""
echo "[2/6] 创建项目目录..."
mkdir -p $PROJECT_DIR
cp -r ./* $PROJECT_DIR/
cd $PROJECT_DIR

# 3. 配置后端
echo ""
echo "[3/6] 配置后端..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. 构建前端
echo ""
echo "[4/6] 构建前端..."
cd ../frontend
npm install
npm run build

# 5. 配置 Nginx
echo ""
echo "[5/6] 配置 Nginx..."
cp backend/nginx.conf /etc/nginx/sites-available/panorama-review
ln -sf /etc/nginx/sites-available/panorama-review /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx

# 6. 配置后端服务
echo ""
echo "[6/6] 配置后端服务..."
cp backend/panorama-backend.service /etc/systemd/system/
systemctl daemon-reload
systemctl start mongod
systemctl enable mongod
systemctl start panorama-backend
systemctl enable panorama-backend

# 初始化数据
echo ""
echo "[初始化] 初始化示例数据..."
cd $PROJECT_DIR/backend
source venv/bin/activate
python init_sample_data.py

echo ""
echo "=========================================="
echo " 部署完成！"
echo "=========================================="
echo ""
echo "访问地址: http://服务器IP"
echo "后端API: http://服务器IP/api"
echo "健康检查: http://服务器IP/health"
echo ""
echo "服务管理:"
echo "  后端服务: systemctl status panorama-backend"
echo "  Nginx服务: systemctl status nginx"
echo "  MongoDB: systemctl status mongod"
