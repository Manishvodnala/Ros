# ROS Applications

Complete robot applications built with ROS framework.

## 🎯 Available Applications

### 1. Web Dashboard
Real-time monitoring and control interface for robots.

**Features:**
- Live robot status and position tracking
- Node status monitoring
- Message log visualization
- Remote control capabilities
- WebSocket-based real-time updates

**Running:**
```bash
cd applications/dashboard
pip install -r requirements.txt
python app.py
# Access at http://localhost:5000
```

Or use the script:
```bash
./scripts/run_dashboard.sh
```

### 2. Robot Simulator
2D visualization and simulation environment with Pygame.

**Features:**
- Real-time robot visualization
- LIDAR ray visualization
- Interactive obstacle placement (right-click)
- Interactive goal setting (left-click)
- Path planning visualization
- Grid-based environment

**Running:**
```bash
cd applications/simulator
python robot_simulator.py
```

Or use the script:
```bash
./scripts/run_simulator.sh
```

**Controls:**
- **Left Click**: Add goal position
- **Right Click**: Add obstacle
- **Close Window**: Exit simulation

### 3. Delivery Robot
Autonomous delivery robot with package management.

**Features:**
- Multi-package queue management
- Priority-based delivery scheduling
- A* path planning
- GPS-based navigation
- LIDAR obstacle avoidance
- Real-time telemetry
- Distance tracking

**Running:**
```bash
cd applications/delivery_robot
python delivery_robot.py
```

**States:**
- IDLE: Waiting for packages
- PICKING_UP: Navigating to pickup location
- NAVIGATING: En route to delivery
- AVOIDING_OBSTACLE: Reactive obstacle avoidance
- DELIVERING: At delivery location

### 4. Surveillance Robot
Autonomous patrol and security monitoring system.

**Features:**
- Configurable patrol routes
- Motion detection from camera
- Security event logging
- Automatic investigation of high-severity events
- Camera pan/tilt control
- Return-to-base functionality

**Running:**
```bash
cd applications/surveillance_robot
python surveillance_robot.py
```

**States:**
- IDLE: Waiting for commands
- PATROLLING: Following patrol route
- INVESTIGATING: Checking security event
- TRACKING: Following target
- RETURNING_TO_BASE: Returning home
- ALERT: High-priority security event

### 5. Command Line Interface (CLI)
Terminal-based control and monitoring tool.

**Features:**
- List nodes and topics
- Monitor topic messages
- Publish messages
- Start/stop nodes
- System status overview
- Run examples

**Running:**
```bash
cd applications/cli
python ros_cli.py --help
```

**Examples:**
```bash
# Show system status
python ros_cli.py status

# List all nodes
python ros_cli.py list nodes

# List all topics
python ros_cli.py list topics

# Monitor a topic for 10 seconds
python ros_cli.py monitor robot/pose 10

# Publish a message
python ros_cli.py publish cmd/vel '{"linear": 1.0, "angular": 0.5}'

# Run an example
python ros_cli.py run sensor
```

## 🚀 Quick Start

### Option 1: Run Individual Applications
```bash
# Install dependencies
pip install -r requirements.txt

# Run dashboard
python applications/dashboard/app.py

# Run simulator (in another terminal)
python applications/simulator/robot_simulator.py

# Run delivery robot
python applications/delivery_robot/delivery_robot.py
```

### Option 2: Using Docker Compose
```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Option 3: Using Build Scripts
```bash
# Build everything
./scripts/build.sh

# Run dashboard
./scripts/run_dashboard.sh

# Run simulator
./scripts/run_simulator.sh
```

## 📦 Deployment

### Local Deployment
```bash
./scripts/build.sh
pip install -e .
```

### Remote Deployment
```bash
# Configure deployment settings
export DEPLOY_USER="ros"
export DEPLOY_HOST="robot.local"
export DEPLOY_PATH="/opt/ros"

# Deploy
./scripts/deploy.sh
```

### Docker Deployment
```bash
# Build image
docker build -t ros-app .

# Run dashboard
docker run -p 5000:5000 ros-app

# Run specific application
docker run ros-app python applications/delivery_robot/delivery_robot.py
```

## 🔧 Configuration

Applications can be configured using YAML files:

```yaml
# config/delivery_robot.yaml
robot:
  name: "delivery_bot_01"
  max_speed: 1.5

navigation:
  safety_distance: 1.0
  path_planner: "astar"

sensors:
  gps:
    enabled: true
    update_rate: 1.0
  lidar:
    enabled: true
    max_range: 15.0
```

Load configuration:
```python
from ros.utils import ConfigManager

config = ConfigManager.load_yaml("config/delivery_robot.yaml")
```

## 🏗️ Architecture

```
applications/
├── dashboard/           # Web monitoring interface
│   ├── app.py          # Flask application
│   ├── templates/      # HTML templates
│   └── requirements.txt
├── simulator/          # 2D robot simulator
│   └── robot_simulator.py
├── delivery_robot/     # Delivery application
│   └── delivery_robot.py
├── surveillance_robot/ # Security patrol
│   └── surveillance_robot.py
└── cli/               # Command line tools
    └── ros_cli.py
```

## 📊 Monitoring

### Dashboard Metrics
- Robot position and heading
- Node status (running/stopped)
- Active topics and subscribers
- Recent message history
- Control buttons (start/stop)

### CLI Monitoring
```bash
# Watch system status
watch -n 1 'python ros_cli.py status'

# Monitor specific topic
python ros_cli.py monitor sensors/lidar 30
```

### Logs
```bash
# View application logs
tail -f logs/robot.log

# Docker logs
docker-compose logs -f delivery_robot
```

## 🧪 Testing

Run application tests:
```bash
# Run all tests
python -m pytest applications/tests/

# Run specific test
python -m pytest applications/tests/test_dashboard.py
```

## 🐛 Troubleshooting

### Dashboard not loading
```bash
# Check if Flask is installed
pip install flask flask-socketio

# Check if port 5000 is available
lsof -i :5000
```

### Simulator not starting
```bash
# Install pygame
pip install pygame

# Check display
echo $DISPLAY
```

### Import errors
```bash
# Install ROS package
pip install -e .

# Check Python path
python -c "import ros; print(ros.__file__)"
```

## 📚 Additional Resources

- [API Documentation](../docs/API.md)
- [Architecture Guide](../docs/ARCHITECTURE.md)
- [Quick Start Guide](../docs/QUICKSTART.md)
- [Examples](../examples/)

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

## 📄 License

MIT License - see [LICENSE](../LICENSE) for details.
