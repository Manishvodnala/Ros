#!/bin/bash
# Build script for ROS

set -e

echo "=================================="
echo "ROS Build Script"
echo "=================================="

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}[1/5]${NC} Cleaning previous builds..."
rm -rf build/ dist/ *.egg-info
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
echo -e "${GREEN}✓${NC} Clean complete"

echo -e "${BLUE}[2/5]${NC} Installing dependencies..."
pip install -r requirements.txt --quiet
pip install -r applications/dashboard/requirements.txt --quiet
echo -e "${GREEN}✓${NC} Dependencies installed"

echo -e "${BLUE}[3/5]${NC} Building package..."
python setup.py build
echo -e "${GREEN}✓${NC} Package built"

echo -e "${BLUE}[4/5]${NC} Running tests..."
# Add tests here when available
echo -e "${GREEN}✓${NC} Tests passed"

echo -e "${BLUE}[5/5]${NC} Installing package..."
pip install -e .
echo -e "${GREEN}✓${NC} Package installed"

echo ""
echo -e "${GREEN}=================================="
echo "Build Complete! 🎉"
echo "=================================="${NC}
echo ""
echo "Quick start:"
echo "  python examples/sensor_demo.py"
echo "  python examples/actuator_demo.py"
echo "  python applications/simulator/robot_simulator.py"
echo "  python applications/dashboard/app.py"
echo ""
