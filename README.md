# ROS - Robotics Operating System

A comprehensive, modular robotics operating system written in Python for building and managing robotic applications.

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 🚀 Features

### Core Framework
- **Node-based Architecture**: Independent, rate-controlled processing units
- **Publish-Subscribe Messaging**: Thread-safe, topic-based communication
- **Hardware Abstraction Layer**: Unified interface for all hardware devices
- **Sensor Support**: Camera, LIDAR, IMU, GPS, Ultrasonic sensors
- **Actuator Control**: Motors, servos, wheels with encoder support
- **Navigation System**: A* path planning, DWA obstacle avoidance, Kalman localization
- **Configuration Management**: YAML/JSON configuration with hot-reload
- **Logging & Diagnostics**: Comprehensive logging with performance metrics

### Complete Applications
- **🌐 Web Dashboard**: Real-time monitoring and control interface
- **🎮 Robot Simulator**: 2D visualization with Pygame
- **📦 Delivery Robot**: Autonomous package delivery system
- **🔒 Surveillance Robot**: Security patrol with motion detection
- **💻 Command Line Interface**: Terminal-based control tools

### Deployment Ready
- Docker support with docker-compose
- Systemd service templates
- Remote deployment scripts
- Production-ready logging

## 📁 Architecture

```
ROS/
├── ros/                  # Core framework
│   ├── core/            # Node system, message bus
│   ├── hal/             # Hardware abstraction
│   ├── sensors/         # Sensor interfaces
│   ├── actuators/       # Motor/servo controllers
│   ├── navigation/      # Path planning & localization
│   └── utils/           # Configuration, logging, math
├── applications/        # Complete robot applications
│   ├── dashboard/       # Web monitoring interface
│   ├── simulator/       # 2D robot simulator
│   ├── delivery_robot/  # Delivery automation
│   ├── surveillance_robot/  # Security patrol
│   └── cli/            # Command line tools
├── examples/           # Code examples
├── docs/              # Documentation
└── scripts/           # Build & deployment scripts
```

## 🔧 Installation

### Quick Install
```bash
# Clone repository
git clone <repository-url>
cd Ros

# Install dependencies
pip install -r requirements.txt

# Install package
pip install -e .
```

### Using Build Script
```bash
./scripts/build.sh
```

### Using Docker
```bash
docker-compose up -d
```

## 🎯 Quick Start

### 1. Run Web Dashboard
```bash
./scripts/run_dashboard.sh
# Access at http://localhost:5000
```

### 2. Run Robot Simulator
```bash
./scripts/run_simulator.sh
# Left-click: Add goal | Right-click: Add obstacle
```

### 3. Run Delivery Robot
```bash
python applications/delivery_robot/delivery_robot.py
```

### 4. Use CLI Tools
```bash
python applications/cli/ros_cli.py status
python applications/cli/ros_cli.py list nodes
python applications/cli/ros_cli.py monitor robot/pose
```

### 5. Create Custom Node
```python
from ros.core import Node, MessageBus

class MyRobotNode(Node):
    def on_start(self):
        # Initialize hardware
        self.subscribe("sensors/lidar", self.on_lidar)

    def update(self):
        # Main control loop (runs at node rate)
        self.publish("status", {"ready": True})

    def on_lidar(self, message):
        # Handle sensor data
        print(f"LIDAR: {message.data}")

# Create and run
bus = MessageBus()
node = MyRobotNode("my_node", bus, rate_hz=10.0)
node.start()
```

## 📚 Examples

### Sensor Demo
```bash
python examples/sensor_demo.py
```
Demonstrates all sensor types: Camera, LIDAR, IMU, GPS, Ultrasonic

### Actuator Demo
```bash
python examples/actuator_demo.py
```
Shows motor, servo, and wheel control

### Simple Robot
```bash
python examples/simple_robot.py
```
Basic wheeled robot with obstacle avoidance

### Autonomous Navigation
```bash
python examples/autonomous_navigation.py
```
Path planning with A* algorithm and obstacle avoidance

## 🐳 Docker Deployment

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services:
- `dashboard`: Web interface on port 5000
- `delivery_robot`: Autonomous delivery system
- `surveillance_robot`: Security patrol system

## 🌐 Web Dashboard

Real-time monitoring and control interface with:
- Live robot position tracking
- Node status display
- Message stream visualization
- Remote start/stop controls
- WebSocket updates

Access at `http://localhost:5000` after starting dashboard.

## 🎮 Robot Simulator

Interactive 2D simulator with:
- Real-time visualization
- LIDAR ray rendering
- Interactive obstacles (right-click)
- Goal setting (left-click)
- Grid-based environment

## 📦 Application: Delivery Robot

Autonomous delivery system featuring:
- Multi-package queue management
- Priority-based scheduling
- GPS navigation
- Obstacle avoidance
- Real-time telemetry
- Distance tracking

**States**: IDLE → PICKING_UP → NAVIGATING → DELIVERING → IDLE

## 🔒 Application: Surveillance Robot

Security patrol system with:
- Configurable patrol routes
- Motion detection
- Event logging
- Auto-investigation
- Camera pan/tilt
- Alert system

**States**: IDLE → PATROLLING → INVESTIGATING → ALERT

## 💻 Command Line Interface

```bash
# System status
ros-cli status

# List resources
ros-cli list nodes
ros-cli list topics

# Monitor topics
ros-cli monitor robot/pose 10

# Publish messages
ros-cli publish cmd/vel '{"linear": 1.0}'

# Run examples
ros-cli run sensor
```

## 📖 Documentation

- [Quick Start Guide](docs/QUICKSTART.md)
- [Architecture Documentation](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)
- [Application Guide](applications/README.md)

## 🧪 Testing

```bash
# Run all tests
python -m pytest

# Run specific test
python -m pytest tests/test_core.py
```

## 🚢 Deployment

### Remote Deployment
```bash
export DEPLOY_USER="ros"
export DEPLOY_HOST="robot.local"
./scripts/deploy.sh
```

### Systemd Service
```bash
# Install as system service
sudo cp scripts/ros-robot.service /etc/systemd/system/
sudo systemctl enable ros-robot
sudo systemctl start ros-robot
```

## 🛠️ Configuration

Create YAML configuration:
```yaml
robot:
  name: "my_robot"
  max_speed: 1.5

sensors:
  camera:
    width: 1280
    height: 720
  lidar:
    max_range: 10.0

navigation:
  path_planner: "astar"
  safety_distance: 0.5
```

Load in code:
```python
from ros.utils import ConfigManager
config = ConfigManager.load_yaml("config.yaml")
```

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

## 🙏 Acknowledgments

Built with modern robotics principles and best practices.

## 📊 Project Statistics

- **50+ Python modules**
- **5 complete applications**
- **5 sensor types supported**
- **3 actuator types**
- **Multiple navigation algorithms**
- **Production-ready deployment**

---

**Ready to build amazing robots? Get started now!** 🤖✨
