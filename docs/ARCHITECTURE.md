# ROS Architecture

## System Overview

ROS (Robotics Operating System) is a modular, node-based framework for building robotic applications.

```
┌─────────────────────────────────────────────────────────┐
│                    Application Layer                     │
│              (User Nodes & Applications)                 │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                   Core System Layer                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Node Manager │  │ Message Bus  │  │    Nodes     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│              Hardware Abstraction Layer                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Sensors    │  │  Actuators   │  │   Devices    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Hardware Layer                        │
│        (Physical Sensors, Motors, Controllers)           │
└─────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Message Bus
- Implements publish-subscribe pattern
- Handles all inter-node communication
- Thread-safe message delivery
- Topic-based routing
- Message history tracking

### 2. Nodes
- Independent processing units
- Run at configurable rates
- Can publish and subscribe to topics
- Lifecycle management (start, update, shutdown)
- Thread-based execution

### 3. Node Manager
- Manages all nodes in the system
- Handles node registration and lifecycle
- Provides system-wide control
- Signal handling for graceful shutdown

### 4. Hardware Abstraction Layer (HAL)
- Unified interface for all hardware devices
- Device status management
- Configuration support
- Device manager for centralized control

## Module Structure

### Core (`ros/core/`)
- `message.py` - Message data structure
- `message_bus.py` - Publish-subscribe communication
- `node.py` - Base node class
- `node_manager.py` - Node lifecycle management

### HAL (`ros/hal/`)
- `device.py` - Base device interface
- `device_manager.py` - Device management

### Sensors (`ros/sensors/`)
- `base_sensor.py` - Base sensor class
- `camera.py` - Camera interface
- `lidar.py` - LIDAR interface
- `imu.py` - IMU interface
- `gps.py` - GPS interface
- `ultrasonic.py` - Ultrasonic sensor interface

### Actuators (`ros/actuators/`)
- `base_actuator.py` - Base actuator class
- `motor.py` - DC motor controller
- `servo.py` - Servo motor controller
- `wheel.py` - Wheel actuator (motor + geometry)

### Navigation (`ros/navigation/`)
- `path_planner.py` - Path planning algorithms (A*)
- `obstacle_avoidance.py` - Obstacle avoidance (DWA, potential fields)
- `localization.py` - Robot localization (odometry, Kalman filter)

### Utils (`ros/utils/`)
- `config.py` - Configuration management (YAML/JSON)
- `logger.py` - Logging utilities
- `math_utils.py` - Mathematical utilities for robotics

## Communication Flow

1. **Sensor Node** reads sensor data
2. **Sensor Node** publishes data to topic (e.g., "sensors/lidar")
3. **Message Bus** delivers message to all subscribers
4. **Control Node** receives sensor data via callback
5. **Control Node** processes data and makes decisions
6. **Control Node** sends commands to actuators
7. **Actuators** execute commands
8. **Localization Node** updates robot pose
9. **Navigation Node** plans next move

## Threading Model

- Each node runs in its own thread
- Message delivery is thread-safe
- Nodes update at their configured rate
- No global interpreter lock (GIL) issues with I/O-bound operations

## Design Patterns

### 1. Publish-Subscribe
Used for all node communication, enabling loose coupling between components.

### 2. Observer
Nodes subscribe to topics and react to messages asynchronously.

### 3. Strategy
Different algorithms (path planning, obstacle avoidance) can be swapped easily.

### 4. Template Method
Base classes define structure; subclasses implement specifics.

### 5. Manager
NodeManager and DeviceManager provide centralized control.

## Extensibility

### Adding a New Sensor
1. Inherit from `BaseSensor`
2. Implement `read()` method
3. Define sensor-specific data structure
4. Register with DeviceManager

### Adding a New Node
1. Inherit from `Node`
2. Implement `update()` method
3. Optionally override `on_start()` and `on_shutdown()`
4. Register with NodeManager

### Adding a New Algorithm
1. Create module in appropriate package
2. Follow existing interface patterns
3. Document algorithm parameters
4. Add example usage

## Performance Considerations

- Node update rates should match sensor/actuator frequencies
- Message bus is optimized for high throughput
- Avoid blocking operations in node update loops
- Use appropriate data structures for large data (e.g., numpy arrays)
- Consider message queue sizes for high-frequency topics

## Error Handling

- Devices report status through `DeviceStatus` enum
- Nodes catch exceptions in update loops
- NodeManager provides system-wide error recovery
- Logging captures all errors and warnings
