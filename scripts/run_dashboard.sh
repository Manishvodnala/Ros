#!/bin/bash
# Run the web dashboard

echo "Starting ROS Web Dashboard..."
echo "=================================="

cd applications/dashboard

# Check if dependencies are installed
if ! python -c "import flask" 2>/dev/null; then
    echo "Installing dashboard dependencies..."
    pip install -r requirements.txt
fi

# Start dashboard
echo "Dashboard will be available at: http://localhost:5000"
echo "Press Ctrl+C to stop"
echo ""

python app.py
