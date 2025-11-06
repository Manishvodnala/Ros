"""
Autonomous Delivery Robot Application
Features: Path planning, obstacle avoidance, package tracking
"""
import sys
sys.path.insert(0, '../..')

from ros.core import Node, MessageBus, NodeManager, Message
from ros.actuators import Wheel
from ros.sensors import GPS, LIDAR, Camera
from ros.navigation import PathPlanner, Waypoint, Localization, Pose2D, ObstacleAvoidance
from ros.utils import setup_logging, ConfigManager
import logging
import time
import numpy as np
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional


class DeliveryState(Enum):
    """Delivery robot states"""
    IDLE = "idle"
    PICKING_UP = "picking_up"
    NAVIGATING = "navigating"
    AVOIDING_OBSTACLE = "avoiding_obstacle"
    DELIVERING = "delivering"
    RETURNING = "returning"
    ERROR = "error"


@dataclass
class DeliveryPackage:
    """Package information"""
    package_id: str
    pickup_location: Waypoint
    delivery_location: Waypoint
    weight: float
    priority: int = 0
    status: str = "pending"


class DeliveryManager(Node):
    """Manages delivery operations"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=1.0)
        self.packages: List[DeliveryPackage] = []
        self.current_package: Optional[DeliveryPackage] = None
        self.completed_deliveries = 0
        self.total_distance = 0.0

    def add_package(self, package: DeliveryPackage):
        """Add package to delivery queue"""
        self.packages.append(package)
        self.packages.sort(key=lambda p: p.priority, reverse=True)
        logging.info(f"Package {package.package_id} added to queue")

    def on_start(self):
        """Initialize delivery manager"""
        self.subscribe("delivery/complete", self.on_delivery_complete)
        logging.info("Delivery manager started")

    def update(self):
        """Manage delivery queue"""
        if self.current_package is None and self.packages:
            # Assign next package
            self.current_package = self.packages.pop(0)
            self.current_package.status = "assigned"

            self.publish("delivery/new_task", {
                'package_id': self.current_package.package_id,
                'pickup': (self.current_package.pickup_location.x,
                          self.current_package.pickup_location.y),
                'delivery': (self.current_package.delivery_location.x,
                           self.current_package.delivery_location.y)
            })

            logging.info(f"Assigned package {self.current_package.package_id}")

        # Publish status
        self.publish("delivery/status", {
            'queue_size': len(self.packages),
            'current_package': self.current_package.package_id if self.current_package else None,
            'completed': self.completed_deliveries,
            'distance': self.total_distance
        })

    def on_delivery_complete(self, message: Message):
        """Handle delivery completion"""
        if self.current_package:
            self.completed_deliveries += 1
            self.total_distance += message.data.get('distance', 0.0)
            logging.info(f"Package {self.current_package.package_id} delivered!")
            self.current_package = None


class NavigationController(Node):
    """Controls robot navigation for deliveries"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=10.0)

        # Hardware
        self.left_wheel = Wheel("left_wheel", wheel_radius=0.08)
        self.right_wheel = Wheel("right_wheel", wheel_radius=0.08)
        self.lidar = LIDAR("lidar", num_points=360, max_range=15.0)
        self.gps = GPS("gps")

        # Navigation
        self.localization = Localization()
        self.path_planner = PathPlanner(grid_size=(200, 200), resolution=0.1)
        self.obstacle_avoidance = ObstacleAvoidance(safety_distance=1.0, max_speed=1.5)

        # State
        self.state = DeliveryState.IDLE
        self.current_path = None
        self.current_waypoint_idx = 0
        self.pickup_location = None
        self.delivery_location = None
        self.wheelbase = 0.4
        self.distance_traveled = 0.0

    def on_start(self):
        """Initialize navigation"""
        self.left_wheel.initialize()
        self.right_wheel.initialize()
        self.lidar.initialize()
        self.gps.initialize({'initial_latitude': 37.7749,
                            'initial_longitude': -122.4194})

        self.subscribe("delivery/new_task", self.on_new_task)
        logging.info("Navigation controller started")

    def on_new_task(self, message: Message):
        """Handle new delivery task"""
        data = message.data
        self.pickup_location = Waypoint(*data['pickup'])
        self.delivery_location = Waypoint(*data['delivery'])

        # Plan path to pickup
        current_pose = self.localization.get_pose()
        start = Waypoint(current_pose.x, current_pose.y)

        self.current_path = self.path_planner.plan_astar(start, self.pickup_location)
        if not self.current_path:
            self.current_path = self.path_planner.plan_straight_line(start, self.pickup_location)

        self.current_waypoint_idx = 0
        self.state = DeliveryState.PICKING_UP
        logging.info(f"Navigating to pickup location")

    def update(self):
        """Navigation control loop"""
        if self.state == DeliveryState.IDLE:
            self._stop_robot()
            return

        # Get current position
        pose = self.localization.get_pose()
        gps_data = self.gps.read()

        # Get LIDAR data
        lidar_data = self.lidar.read()

        # Check for obstacles
        min_distance = np.min(lidar_data.ranges)
        if min_distance < 0.5:
            self.state = DeliveryState.AVOIDING_OBSTACLE

        # State machine
        if self.state == DeliveryState.PICKING_UP:
            self._navigate_to_waypoint(pose, self.pickup_location)

            if self._reached_waypoint(pose, self.pickup_location):
                logging.info("Reached pickup location")
                self._stop_robot()
                time.sleep(2.0)  # Simulate loading

                # Plan path to delivery
                self.current_path = self.path_planner.plan_astar(
                    self.pickup_location, self.delivery_location)
                self.current_waypoint_idx = 0
                self.state = DeliveryState.NAVIGATING
                logging.info("Package loaded, navigating to delivery")

        elif self.state == DeliveryState.NAVIGATING:
            self._navigate_to_waypoint(pose, self.delivery_location)

            if self._reached_waypoint(pose, self.delivery_location):
                logging.info("Reached delivery location")
                self._stop_robot()
                time.sleep(2.0)  # Simulate unloading

                # Delivery complete
                self.publish("delivery/complete", {
                    'distance': self.distance_traveled
                })

                self.state = DeliveryState.IDLE
                logging.info("Delivery complete!")

        elif self.state == DeliveryState.AVOIDING_OBSTACLE:
            self._avoid_obstacle(lidar_data)

            # Return to navigation if clear
            if min_distance > 1.0:
                self.state = DeliveryState.NAVIGATING

        # Publish telemetry
        self.publish("robot/telemetry", {
            'state': self.state.value,
            'position': (pose.x, pose.y, pose.theta),
            'gps': (gps_data.latitude, gps_data.longitude),
            'distance_traveled': self.distance_traveled
        })

    def _navigate_to_waypoint(self, pose: Pose2D, waypoint: Waypoint):
        """Navigate towards a waypoint"""
        # Calculate heading to waypoint
        dx = waypoint.x - pose.x
        dy = waypoint.y - pose.y
        desired_heading = np.arctan2(dy, dx)

        # Calculate heading error
        heading_error = desired_heading - pose.theta
        while heading_error > np.pi:
            heading_error -= 2 * np.pi
        while heading_error < -np.pi:
            heading_error += 2 * np.pi

        # Proportional control
        angular_velocity = 1.0 * heading_error
        linear_velocity = 1.0 * (1.0 - abs(heading_error) / np.pi)

        self._set_velocity(linear_velocity, angular_velocity)

    def _avoid_obstacle(self, lidar_data):
        """Reactive obstacle avoidance"""
        # Find direction with most clearance
        ranges = np.array(lidar_data.ranges)
        angles = np.array(lidar_data.angles)

        # Find max range direction
        max_idx = np.argmax(ranges)
        avoid_angle = angles[max_idx]

        # Turn towards clearest direction
        angular_velocity = 0.5 * avoid_angle
        linear_velocity = 0.2

        self._set_velocity(linear_velocity, angular_velocity)

    def _set_velocity(self, linear: float, angular: float):
        """Set robot velocity"""
        left_vel = linear - (angular * self.wheelbase / 2.0)
        right_vel = linear + (angular * self.wheelbase / 2.0)

        self.left_wheel.set_velocity(left_vel)
        self.right_wheel.set_velocity(right_vel)

        # Update localization
        dt = 1.0 / self.rate_hz
        self.localization.update_velocity(linear, angular, dt)

        # Track distance
        self.distance_traveled += abs(linear) * dt

    def _stop_robot(self):
        """Stop the robot"""
        self.left_wheel.set_velocity(0.0)
        self.right_wheel.set_velocity(0.0)

    def _reached_waypoint(self, pose: Pose2D, waypoint: Waypoint,
                         threshold: float = 0.3) -> bool:
        """Check if reached waypoint"""
        dx = waypoint.x - pose.x
        dy = waypoint.y - pose.y
        distance = np.sqrt(dx**2 + dy**2)
        return distance < threshold


def main():
    """Main delivery robot application"""
    setup_logging(level=logging.INFO)

    logging.info("=" * 60)
    logging.info("AUTONOMOUS DELIVERY ROBOT SYSTEM")
    logging.info("=" * 60)

    # Create message bus and node manager
    message_bus = MessageBus()
    node_manager = NodeManager(message_bus)

    # Create nodes
    delivery_manager = DeliveryManager("delivery_manager", message_bus)
    nav_controller = NavigationController("nav_controller", message_bus)

    # Register nodes
    node_manager.register_node(delivery_manager)
    node_manager.register_node(nav_controller)

    # Add some test packages
    delivery_manager.add_package(DeliveryPackage(
        package_id="PKG001",
        pickup_location=Waypoint(5.0, 5.0),
        delivery_location=Waypoint(15.0, 15.0),
        weight=2.5,
        priority=1
    ))

    delivery_manager.add_package(DeliveryPackage(
        package_id="PKG002",
        pickup_location=Waypoint(8.0, 3.0),
        delivery_location=Waypoint(12.0, 8.0),
        weight=1.2,
        priority=2
    ))

    # Start system
    logging.info("Starting delivery robot system...")
    node_manager.start_all()

    # Run for demo (or until interrupted)
    try:
        time.sleep(60)  # Run for 60 seconds
    except KeyboardInterrupt:
        logging.info("Interrupted by user")

    # Shutdown
    logging.info("Shutting down delivery robot system...")
    node_manager.stop_all()


if __name__ == "__main__":
    main()
