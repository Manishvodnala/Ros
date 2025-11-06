"""
Autonomous navigation robot example with path planning
"""
import sys
sys.path.insert(0, '..')

from ros.core import Node, MessageBus, NodeManager, Message
from ros.actuators import Wheel
from ros.sensors import LIDAR
from ros.navigation import PathPlanner, Waypoint, Localization, ObstacleAvoidance
from ros.utils import setup_logging
import logging
import time
import numpy as np


class NavigationNode(Node):
    """Node for autonomous navigation"""

    def __init__(self, name: str, message_bus: MessageBus):
        super().__init__(name, message_bus, rate_hz=10.0)

        # Components
        self.left_wheel = Wheel("left_wheel", wheel_radius=0.05)
        self.right_wheel = Wheel("right_wheel", wheel_radius=0.05)
        self.lidar = LIDAR("lidar", num_points=360, max_range=10.0)
        self.localization = Localization()
        self.path_planner = PathPlanner(grid_size=(100, 100), resolution=0.1)
        self.obstacle_avoidance = ObstacleAvoidance(safety_distance=0.5, max_speed=0.5)

        # State
        self.current_path = None
        self.current_waypoint_idx = 0
        self.goal = Waypoint(5.0, 5.0)
        self.wheelbase = 0.3  # meters

    def on_start(self):
        """Initialize navigation"""
        # Initialize hardware
        self.left_wheel.initialize()
        self.right_wheel.initialize()
        self.lidar.initialize()

        # Plan initial path
        start = Waypoint(0.0, 0.0)
        self.current_path = self.path_planner.plan_astar(start, self.goal)

        if self.current_path:
            logging.info(f"Path planned with {len(self.current_path.waypoints)} waypoints")
        else:
            logging.warning("No path found, using straight line")
            self.current_path = self.path_planner.plan_straight_line(start, self.goal)

    def update(self):
        """Navigation control loop"""
        # Get current pose
        current_pose = self.localization.get_pose()

        # Check if reached goal
        if self._reached_waypoint(current_pose, self.goal):
            self.left_wheel.set_velocity(0.0)
            self.right_wheel.set_velocity(0.0)
            logging.info("Goal reached!")
            return

        # Get LIDAR data for obstacle avoidance
        lidar_data = self.lidar.read()

        # Calculate control commands
        target_waypoint = self.current_path.waypoints[
            min(self.current_waypoint_idx, len(self.current_path.waypoints) - 1)
        ]

        # Calculate desired heading
        dx = target_waypoint.x - current_pose.x
        dy = target_waypoint.y - current_pose.y
        desired_heading = np.arctan2(dy, dx)

        # Calculate heading error
        heading_error = desired_heading - current_pose.theta

        # Normalize heading error to [-pi, pi]
        while heading_error > np.pi:
            heading_error -= 2 * np.pi
        while heading_error < -np.pi:
            heading_error += 2 * np.pi

        # Simple proportional control
        angular_velocity = 0.5 * heading_error
        linear_velocity = 0.3 * (1.0 - abs(heading_error) / np.pi)

        # Convert to wheel velocities
        left_vel = linear_velocity - (angular_velocity * self.wheelbase / 2.0)
        right_vel = linear_velocity + (angular_velocity * self.wheelbase / 2.0)

        # Set wheel velocities
        self.left_wheel.set_velocity(left_vel)
        self.right_wheel.set_velocity(right_vel)

        # Update localization
        dt = 1.0 / self.rate_hz
        self.localization.update_velocity(linear_velocity, angular_velocity, dt)

        # Check if reached current waypoint
        if self._reached_waypoint(current_pose, target_waypoint):
            self.current_waypoint_idx += 1
            logging.info(f"Reached waypoint {self.current_waypoint_idx}")

    def _reached_waypoint(self, pose, waypoint, threshold=0.2):
        """Check if reached a waypoint"""
        from ros.navigation.localization import Pose2D
        target_pose = Pose2D(waypoint.x, waypoint.y, 0.0)
        return pose.distance_to(target_pose) < threshold


def main():
    """Main function"""
    # Setup logging
    setup_logging(level=logging.INFO)

    # Create message bus and node manager
    message_bus = MessageBus()
    node_manager = NodeManager(message_bus)

    # Create navigation node
    nav_node = NavigationNode("navigation_node", message_bus)

    # Register node
    node_manager.register_node(nav_node)

    # Start navigation
    logging.info("Starting autonomous navigation...")
    node_manager.start_all()

    # Run until goal reached or interrupted
    try:
        time.sleep(60)  # Run for up to 60 seconds
    except KeyboardInterrupt:
        logging.info("Interrupted by user")

    # Stop
    logging.info("Stopping navigation...")
    node_manager.stop_all()


if __name__ == "__main__":
    main()
