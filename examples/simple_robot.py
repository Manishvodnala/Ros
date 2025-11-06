"""
Simple wheeled robot example
"""
import sys
import time
sys.path.insert(0, '..')

from ros.core import Node, MessageBus, NodeManager, Message
from ros.actuators import Wheel
from ros.sensors import Ultrasonic, IMU
from ros.navigation import Localization
from ros.utils import setup_logging
import logging


class SensorNode(Node):
    """Node for reading sensors"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=10.0)
        self.ultrasonic = Ultrasonic("front_sensor", max_range=2.0)
        self.imu = IMU("imu_sensor")

    def on_start(self):
        """Initialize sensors"""
        self.ultrasonic.initialize()
        self.imu.initialize()
        logging.info("Sensors initialized")

    def update(self):
        """Read sensors and publish data"""
        # Read ultrasonic
        distance_data = self.ultrasonic.read()
        self.publish("sensors/ultrasonic", distance_data.to_dict())

        # Read IMU
        imu_data = self.imu.read()
        self.publish("sensors/imu", imu_data.to_dict())


class ControlNode(Node):
    """Node for robot control"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=10.0)
        self.left_wheel = Wheel("left_wheel", wheel_radius=0.05)
        self.right_wheel = Wheel("right_wheel", wheel_radius=0.05)
        self.obstacle_distance = 10.0  # Large initial value

    def on_start(self):
        """Initialize actuators"""
        self.left_wheel.initialize()
        self.right_wheel.initialize()

        # Subscribe to sensor data
        self.subscribe("sensors/ultrasonic", self.on_ultrasonic_data)
        logging.info("Control node initialized")

    def on_ultrasonic_data(self, message: Message):
        """Handle ultrasonic data"""
        self.obstacle_distance = message.data['distance']

    def update(self):
        """Control loop"""
        # Simple obstacle avoidance behavior
        if self.obstacle_distance < 0.5:
            # Obstacle detected - stop
            self.left_wheel.set_velocity(0.0)
            self.right_wheel.set_velocity(0.0)
            logging.info("Obstacle detected! Stopping.")
        elif self.obstacle_distance < 1.0:
            # Close to obstacle - slow down
            self.left_wheel.set_velocity(0.1)
            self.right_wheel.set_velocity(0.1)
            logging.info("Slowing down...")
        else:
            # Clear path - move forward
            self.left_wheel.set_velocity(0.3)
            self.right_wheel.set_velocity(0.3)


class LocalizationNode(Node):
    """Node for robot localization"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=20.0)
        self.localization = Localization()
        self.last_time = time.time()

    def on_start(self):
        """Initialize localization"""
        logging.info("Localization node initialized")

    def update(self):
        """Update robot pose"""
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time

        # Simulated velocity (in real robot, read from wheel encoders)
        linear_vel = 0.2  # m/s
        angular_vel = 0.0  # rad/s

        # Update pose
        pose = self.localization.update_velocity(linear_vel, angular_vel, dt)

        # Publish pose
        self.publish("robot/pose", {
            'x': pose.x,
            'y': pose.y,
            'theta': pose.theta
        })


def main():
    """Main function"""
    # Setup logging
    setup_logging(level=logging.INFO)

    # Create message bus and node manager
    message_bus = MessageBus()
    node_manager = NodeManager(message_bus)

    # Create nodes
    sensor_node = SensorNode("sensor_node", message_bus)
    control_node = ControlNode("control_node", message_bus)
    localization_node = LocalizationNode("localization_node", message_bus)

    # Register nodes
    node_manager.register_node(sensor_node)
    node_manager.register_node(control_node)
    node_manager.register_node(localization_node)

    # Start all nodes
    logging.info("Starting simple robot...")
    node_manager.start_all()

    # Run for 10 seconds
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        logging.info("Interrupted by user")

    # Stop all nodes
    logging.info("Stopping robot...")
    node_manager.stop_all()


if __name__ == "__main__":
    main()
