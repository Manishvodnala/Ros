#!/bin/bash
# Run the robot simulator

echo "Starting ROS Robot Simulator..."
echo "=================================="

cd applications/simulator

# Check if pygame is installed
if ! python -c "import pygame" 2>/dev/null; then
    echo "Installing pygame..."
    pip install pygame
fi

echo "Controls:"
echo "  Left Click: Add goal"
echo "  Right Click: Add obstacle"
echo "  Close window to exit"
echo ""

python robot_simulator.py
