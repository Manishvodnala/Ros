# Quick Start Guide

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Ros
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the package:
```bash
pip install -e .
```

## Basic Usage

### Creating a Simple Node

```python
from ros.core import Node, MessageBus

class MyNode(Node):
    def update(self):
        # Your update logic here
        self.publish("my_topic", {"data": "hello"})

    def on_start(self):
        print("Node started!")

# Create and run
bus = MessageBus()
node = MyNode("my_node", bus)
node.start()
```

### Running Examples

#### Sensor Demo
```bash
cd examples
python sensor_demo.py
```

#### Actuator Demo
```bash
cd examples
python actuator_demo.py
```

#### Simple Robot
```bash
cd examples
python simple_robot.py
```

#### Autonomous Navigation
```bash
cd examples
python autonomous_navigation.py
```

## Core Concepts

### Nodes
Nodes are independent processing units that run at a specified rate. They can:
- Publish messages to topics
- Subscribe to topics
- Process sensor data
- Control actuators

### Message Bus
The message bus handles all inter-node communication using a publish-subscribe pattern.

### Sensors
ROS provides interfaces for:
- Camera (image capture)
- LIDAR (distance scanning)
- IMU (motion tracking)
- GPS (positioning)
- Ultrasonic (proximity detection)

### Actuators
Control hardware components:
- Motors (speed control)
- Servos (angle control)
- Wheels (velocity control)

### Navigation
Built-in navigation capabilities:
- Path planning (A* algorithm)
- Obstacle avoidance (DWA, potential fields)
- Localization (odometry, Kalman filter)

## Configuration

Create a YAML configuration file:

```yaml
robot:
  name: "my_robot"
  max_speed: 1.0

sensors:
  camera:
    enabled: true
    width: 640
    height: 480
```

Load it in your code:

```python
from ros.utils import ConfigManager

config = ConfigManager.load_yaml("config.yaml")
camera_width = config.get("sensors.camera.width")
```

## Next Steps

- Check out the [API Documentation](API.md)
- Review the [Architecture Guide](ARCHITECTURE.md)
- Explore more [Examples](../examples/)
