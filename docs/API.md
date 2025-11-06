# API Reference

## Core Module

### Node

Base class for all ROS nodes.

```python
class Node(ABC):
    def __init__(self, name: str, message_bus: MessageBus, rate_hz: float = 10.0)
    def start() -> None
    def stop() -> None
    def publish(topic: str, data: Any, metadata: Optional[Dict] = None) -> None
    def subscribe(topic: str, callback: Callable[[Message], None]) -> None
    def update() -> None  # Abstract - must implement
    def on_start() -> None  # Optional override
    def on_shutdown() -> None  # Optional override
```

### MessageBus

Central communication hub.

```python
class MessageBus:
    def __init__(self, max_queue_size: int = 1000)
    def subscribe(topic: str, callback: Callable[[Message], None]) -> None
    def unsubscribe(topic: str, callback: Callable[[Message], None]) -> None
    def publish(message: Message) -> None
    def get_topics() -> List[str]
    def get_message_history(topic: Optional[str] = None, limit: int = 10) -> List[Message]
```

### NodeManager

Manages node lifecycle.

```python
class NodeManager:
    def __init__(self, message_bus: Optional[MessageBus] = None)
    def register_node(node: Node) -> None
    def unregister_node(name: str) -> None
    def start_all() -> None
    def stop_all() -> None
    def spin() -> None  # Blocking
```

## Sensors

### Camera

```python
class Camera(BaseSensor):
    def __init__(self, camera_id: str, width: int = 640, height: int = 480, fps: int = 30)
    def read() -> CameraData
    def set_resolution(width: int, height: int) -> bool
```

### LIDAR

```python
class LIDAR(BaseSensor):
    def __init__(self, lidar_id: str, num_points: int = 360,
                 max_range: float = 10.0, scan_rate: float = 10.0)
    def read() -> LIDARData
    def filter_range(data: LIDARData, min_dist: float, max_dist: float) -> LIDARData
```

### IMU

```python
class IMU(BaseSensor):
    def __init__(self, imu_id: str, sample_rate: float = 100.0)
    def read() -> IMUData
    def calibrate() -> bool
```

### GPS

```python
class GPS(BaseSensor):
    def __init__(self, gps_id: str, update_rate: float = 1.0)
    def read() -> GPSData
    def set_position(latitude: float, longitude: float, altitude: float = 0.0) -> None
    def get_distance_to(latitude: float, longitude: float) -> float
```

### Ultrasonic

```python
class Ultrasonic(BaseSensor):
    def __init__(self, sensor_id: str, min_range: float = 0.02,
                 max_range: float = 4.0, sample_rate: float = 20.0)
    def read() -> UltrasonicData
    def read_multiple(num_samples: int = 5) -> UltrasonicData
```

## Actuators

### Motor

```python
class Motor(BaseActuator):
    def __init__(self, motor_id: str, max_rpm: float = 6000.0, has_encoder: bool = False)
    def set_speed(speed: float, mode: str = "normalized") -> bool
    def get_rpm() -> float
    def get_encoder_position() -> float
```

### Servo

```python
class Servo(BaseActuator):
    def __init__(self, servo_id: str, min_angle: float = 0.0,
                 max_angle: float = 180.0, default_speed: float = 60.0)
    def set_angle(angle: float, speed: Optional[float] = None) -> bool
    def center() -> bool
    def is_at_target(tolerance: float = 1.0) -> bool
```

### Wheel

```python
class Wheel(Motor):
    def __init__(self, wheel_id: str, wheel_radius: float = 0.05,
                 max_rpm: float = 300.0, has_encoder: bool = True)
    def set_velocity(velocity: float) -> bool
    def get_velocity() -> float
    def get_distance_traveled() -> float
```

## Navigation

### PathPlanner

```python
class PathPlanner:
    def __init__(self, grid_size: Tuple[int, int] = (100, 100), resolution: float = 0.1)
    def plan_straight_line(start: Waypoint, goal: Waypoint) -> Path
    def plan_astar(start: Waypoint, goal: Waypoint) -> Optional[Path]
    def smooth_path(path: Path, smoothing_factor: float = 0.5) -> Path
    def set_obstacle(x: float, y: float, radius: float = 0.5) -> None
```

### ObstacleAvoidance

```python
class ObstacleAvoidance:
    def __init__(self, safety_distance: float = 0.5, max_speed: float = 1.0)
    def compute_velocity_dwa(current_velocity: Tuple[float, float],
                            goal: Waypoint,
                            obstacles: List[Tuple[float, float]]) -> Tuple[float, float]
    def potential_field(robot_pos: Waypoint, goal: Waypoint,
                       obstacles: List[Tuple[float, float]]) -> Tuple[float, float]
```

### Localization

```python
class Localization:
    def __init__()
    def update_odometry(delta_left: float, delta_right: float, wheelbase: float) -> Pose2D
    def update_velocity(linear_vel: float, angular_vel: float, dt: float) -> Pose2D
    def kalman_filter_update(measurement: Pose2D,
                            measurement_covariance: np.ndarray) -> Pose2D
    def get_pose() -> Pose2D
    def set_pose(pose: Pose2D) -> None
```

## Utilities

### Config

```python
class Config:
    def get(key: str, default: Any = None) -> Any
    def set(key: str, value: Any) -> None
    def to_dict() -> Dict[str, Any]

class ConfigManager:
    @staticmethod
    def load_yaml(file_path: str) -> Config

    @staticmethod
    def save_yaml(config: Config, file_path: str) -> bool
```

### Logger

```python
def setup_logging(level: int = logging.INFO,
                 log_file: Optional[str] = None,
                 format_string: Optional[str] = None) -> None

def get_logger(name: str, level: Optional[int] = None) -> logging.Logger
```

### Math Utils

```python
def clamp(value: float, min_value: float, max_value: float) -> float
def normalize_angle(angle: float) -> float
def quaternion_to_euler(w: float, x: float, y: float, z: float) -> Tuple[float, float, float]
def euler_to_quaternion(roll: float, pitch: float, yaw: float) -> Tuple[float, float, float, float]
def distance_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float
```

## Data Structures

### Message

```python
@dataclass
class Message:
    topic: str
    data: Any
    sender: str = ""
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)
```

### Pose2D

```python
@dataclass
class Pose2D:
    x: float  # meters
    y: float  # meters
    theta: float  # radians
```

### Waypoint

```python
@dataclass
class Waypoint:
    x: float
    y: float
    heading: Optional[float] = None
```
