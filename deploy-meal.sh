#!/bin/bash
# Meal Agent 一键部署
# 在 Git Bash 里运行：bash deploy-meal.sh

SERVER="root@121.196.231.160"
DIR="/opt/meal-agent"
: ${DEEPSEEK_API_KEY:?DEEPSEEK_API_KEY must be set before deployment}

echo "=== 1. 创建目录 ==="
ssh $SERVER "mkdir -p $DIR"

echo "=== 2. 上传文件 ==="
scp server.py data.py nutrition.py requirements.txt $SERVER:$DIR/

echo "=== 3. 创建 .env ==="
ssh $SERVER "cat > $DIR/.env << 'EOF'
DEEPSEEK_API_KEY=$DEEPSEEK_API_KEY
EOF"

echo "=== 4. 装依赖 ==="
ssh $SERVER "pip3 install -r $DIR/requirements.txt"

echo "=== 5. 创建 systemd ==="
ssh $SERVER "cat > /etc/systemd/system/meal-agent.service << 'EOF'
[Unit]
Description=Meal Agent API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/meal-agent
ExecStart=/usr/bin/python3 /opt/meal-agent/server.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF"

echo "=== 6. 放行端口 ==="
ssh $SERVER "ufw allow 8001"

echo "=== 7. 启动 ==="
ssh $SERVER "systemctl daemon-reload && systemctl enable meal-agent && systemctl restart meal-agent"

echo ""
echo "=== 完成 ==="
echo "测试: curl http://121.196.231.160:8001/health"
echo "别忘了阿里云安全组加 TCP 8001！"
