#!/bin/bash
# 全景复盘系统 - 一键部署脚本（前端服务代理模式）
# 使用方式: sudo bash deploy.sh

set -e

# 配置
PROJECT_DIR="/opt/panorama-review"
FRONTEND_PORT="18888"
BACKEND_PORT="18889"

echo "=========================================="
echo " 全景复盘系统部署脚本"
echo " 模式: 前端服务代理（仅暴露18888端口）"
echo "=========================================="

# 1. 安装依赖
echo ""
echo "[1/5] 安装系统依赖..."
apt update && apt install -y python3 python3-venv python3-dev git curl nodejs npm mongodb-org

# 2. 创建项目目录
echo ""
echo "[2/5] 创建项目目录..."
mkdir -p $PROJECT_DIR
cp -r ./* $PROJECT_DIR/
cd $PROJECT_DIR

# 3. 配置后端
echo ""
echo "[3/5] 配置后端..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. 构建前端
echo ""
echo "[4/5] 构建前端..."
cd ../frontend
npm install
npm run build

# 5. 配置前端服务（带代理）
echo ""
echo "[5/5] 配置前端服务..."
npm install -g serve

# 创建代理服务器
cat > /opt/panorama-review/frontend/server.js << 'EOF'
const http = require('http');
const httpProxy = require('http-proxy');
const path = require('path');
const fs = require('fs');

const proxy = httpProxy.createProxyServer({});
const PORT = 18888;
const BACKEND_URL = 'http://127.0.0.1:18889';

const mimeTypes = {
  '.html': 'text/html',
  '.js': 'application/javascript',
  '.css': 'text/css',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
};

const server = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) {
    proxy.web(req, res, { target: BACKEND_URL });
  } else {
    let filePath = '.' + req.url;
    if (filePath === './') filePath = './index.html';
    
    const extname = String(path.extname(filePath)).toLowerCase();
    const contentType = mimeTypes[extname] || 'application/octet-stream';
    
    fs.readFile(`dist/${filePath}`, (error, content) => {
      if (error) {
        fs.readFile('./dist/index.html', (err, content) => {
          res.writeHead(200, { 'Content-Type': 'text/html' });
          res.end(content, 'utf-8');
        });
      } else {
        res.writeHead(200, { 'Content-Type': contentType });
        res.end(content, 'utf-8');
      }
    });
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`Server running on http://0.0.0.0:${PORT}`);
});
EOF

npm install http-proxy

# 创建前端服务配置
cat > /etc/systemd/system/panorama-frontend.service << 'EOF'
[Unit]
Description=Panorama Review Frontend
After=network.target panorama-backend.service
Requires=panorama-backend.service

[Service]
User=www-data
WorkingDirectory=/opt/panorama-review/frontend
ExecStart=/usr/bin/node server.js
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 配置后端服务
cp backend/panorama-backend.service /etc/systemd/system/
systemctl daemon-reload
systemctl start mongod
systemctl enable mongod
systemctl start panorama-backend
systemctl enable panorama-backend
systemctl start panorama-frontend
systemctl enable panorama-frontend

# 开放端口
ufw allow $FRONTEND_PORT/tcp

# 复制启动脚本
echo ""
echo "[安装] 安装一键启动脚本..."
cp start.sh /usr/local/bin/panorama
chmod +x /usr/local/bin/panorama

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
echo "访问地址:"
echo "  前端页面: http://服务器IP:$FRONTEND_PORT"
echo "  后端API: http://服务器IP:$FRONTEND_PORT/api"
echo ""
echo "服务管理（一键启动脚本）:"
echo "  panorama start     - 启动所有服务"
echo "  panorama stop      - 停止所有服务"
echo "  panorama restart   - 重启所有服务"
echo "  panorama status    - 查看服务状态"
echo ""
echo "服务管理（systemctl方式）:"
echo "  systemctl status panorama-backend"
echo "  systemctl status panorama-frontend"
echo "  systemctl status mongod"
echo ""
echo "⚠️  安全说明:"
echo "  - 仅暴露前端端口 $FRONTEND_PORT"
echo "  - 后端端口 $BACKEND_PORT 仅本地访问"
echo "  - API请求通过前端服务代理转发"
