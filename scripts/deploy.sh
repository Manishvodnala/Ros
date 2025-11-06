#!/bin/bash
# Deployment script for ROS applications

set -e

echo "=================================="
echo "ROS Deployment Script"
echo "=================================="

# Configuration
DEPLOY_USER=${DEPLOY_USER:-"ros"}
DEPLOY_HOST=${DEPLOY_HOST:-"robot.local"}
DEPLOY_PATH=${DEPLOY_PATH:-"/opt/ros"}
SERVICE_NAME=${SERVICE_NAME:-"ros-robot"}

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Deployment Configuration:${NC}"
echo "  User: $DEPLOY_USER"
echo "  Host: $DEPLOY_HOST"
echo "  Path: $DEPLOY_PATH"
echo ""

read -p "Continue with deployment? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]
then
    exit 0
fi

echo -e "${BLUE}[1/5]${NC} Building package..."
./scripts/build.sh
echo -e "${GREEN}✓${NC} Build complete"

echo -e "${BLUE}[2/5]${NC} Creating deployment package..."
tar -czf ros-deploy.tar.gz \
    --exclude='*.pyc' \
    --exclude='__pycache__' \
    --exclude='.git' \
    --exclude='logs' \
    ros/ examples/ applications/ requirements.txt setup.py
echo -e "${GREEN}✓${NC} Package created"

echo -e "${BLUE}[3/5]${NC} Transferring to remote host..."
scp ros-deploy.tar.gz $DEPLOY_USER@$DEPLOY_HOST:/tmp/
echo -e "${GREEN}✓${NC} Transfer complete"

echo -e "${BLUE}[4/5]${NC} Installing on remote host..."
ssh $DEPLOY_USER@$DEPLOY_HOST << 'ENDSSH'
set -e
sudo mkdir -p $DEPLOY_PATH
cd $DEPLOY_PATH
sudo tar -xzf /tmp/ros-deploy.tar.gz
sudo pip3 install -r requirements.txt
sudo pip3 install -e .
rm /tmp/ros-deploy.tar.gz
ENDSSH
echo -e "${GREEN}✓${NC} Installation complete"

echo -e "${BLUE}[5/5]${NC} Setting up systemd service..."
cat > /tmp/ros-robot.service << EOF
[Unit]
Description=ROS Robot Service
After=network.target

[Service]
Type=simple
User=$DEPLOY_USER
WorkingDirectory=$DEPLOY_PATH
ExecStart=/usr/bin/python3 applications/delivery_robot/delivery_robot.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

scp /tmp/ros-robot.service $DEPLOY_USER@$DEPLOY_HOST:/tmp/
ssh $DEPLOY_USER@$DEPLOY_HOST "sudo mv /tmp/ros-robot.service /etc/systemd/system/ && sudo systemctl daemon-reload"
rm /tmp/ros-robot.service
echo -e "${GREEN}✓${NC} Service configured"

# Cleanup
rm ros-deploy.tar.gz

echo ""
echo -e "${GREEN}=================================="
echo "Deployment Complete! 🚀"
echo "=================================="${NC}
echo ""
echo "To start the service:"
echo "  ssh $DEPLOY_USER@$DEPLOY_HOST"
echo "  sudo systemctl start $SERVICE_NAME"
echo "  sudo systemctl enable $SERVICE_NAME"
echo ""
echo "To check status:"
echo "  sudo systemctl status $SERVICE_NAME"
echo "  sudo journalctl -u $SERVICE_NAME -f"
echo ""
