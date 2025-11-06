"""
2D Robot Simulator with Pygame visualization
"""
import pygame
import numpy as np
import sys
sys.path.insert(0, '../..')

from ros.core import Node, MessageBus, NodeManager, Message
from ros.navigation import Localization, Pose2D, PathPlanner, Waypoint
from ros.utils import setup_logging
import logging
from typing import List, Tuple


class SimulatedEnvironment:
    """Simulated environment with obstacles and goals"""

    def __init__(self, width: int = 800, height: int = 600):
        """
        Initialize simulation environment

        Args:
            width: Environment width in pixels
            height: Environment height in pixels
        """
        self.width = width
        self.height = height
        self.obstacles = []  # List of (x, y, radius)
        self.goals = []      # List of (x, y)
        self.scale = 50.0    # pixels per meter

    def add_obstacle(self, x: float, y: float, radius: float):
        """Add circular obstacle"""
        self.obstacles.append((x, y, radius))

    def add_goal(self, x: float, y: float):
        """Add goal position"""
        self.goals.append((x, y))

    def check_collision(self, x: float, y: float, robot_radius: float = 0.3) -> bool:
        """Check if position collides with obstacles"""
        for ox, oy, orad in self.obstacles:
            dist = np.sqrt((x - ox)**2 + (y - oy)**2)
            if dist < robot_radius + orad:
                return True
        return False

    def world_to_screen(self, x: float, y: float) -> Tuple[int, int]:
        """Convert world coordinates to screen coordinates"""
        sx = int(x * self.scale)
        sy = int(self.height - y * self.scale)
        return (sx, sy)

    def screen_to_world(self, sx: int, sy: int) -> Tuple[float, float]:
        """Convert screen coordinates to world coordinates"""
        x = sx / self.scale
        y = (self.height - sy) / self.scale
        return (x, y)


class SimulatorRenderer:
    """Pygame renderer for simulation"""

    def __init__(self, environment: SimulatedEnvironment):
        """Initialize renderer"""
        pygame.init()
        self.environment = environment
        self.screen = pygame.display.set_mode((environment.width, environment.height))
        pygame.display.set_caption("ROS Robot Simulator")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)

        # Colors
        self.COLOR_BG = (30, 30, 40)
        self.COLOR_ROBOT = (64, 200, 180)
        self.COLOR_OBSTACLE = (230, 70, 100)
        self.COLOR_GOAL = (100, 230, 100)
        self.COLOR_PATH = (100, 150, 230)
        self.COLOR_SENSOR = (255, 200, 50)
        self.COLOR_TEXT = (200, 200, 200)
        self.COLOR_GRID = (50, 50, 60)

    def render(self, robot_pose: Pose2D, path: List[Waypoint] = None,
               sensor_data: dict = None, info: dict = None):
        """Render the simulation"""
        self.screen.fill(self.COLOR_BG)

        # Draw grid
        self._draw_grid()

        # Draw path
        if path:
            self._draw_path(path)

        # Draw obstacles
        for ox, oy, radius in self.environment.obstacles:
            pos = self.environment.world_to_screen(ox, oy)
            pixel_radius = int(radius * self.environment.scale)
            pygame.draw.circle(self.screen, self.COLOR_OBSTACLE, pos, pixel_radius)

        # Draw goals
        for gx, gy in self.environment.goals:
            pos = self.environment.world_to_screen(gx, gy)
            pygame.draw.circle(self.screen, self.COLOR_GOAL, pos, 15)
            pygame.draw.circle(self.screen, self.COLOR_GOAL, pos, 15, 2)

        # Draw robot
        self._draw_robot(robot_pose)

        # Draw sensor data
        if sensor_data:
            self._draw_sensors(robot_pose, sensor_data)

        # Draw info
        if info:
            self._draw_info(info)

        pygame.display.flip()
        self.clock.tick(30)  # 30 FPS

    def _draw_grid(self):
        """Draw background grid"""
        grid_size = int(self.environment.scale)
        for x in range(0, self.environment.width, grid_size):
            pygame.draw.line(self.screen, self.COLOR_GRID, (x, 0),
                           (x, self.environment.height), 1)
        for y in range(0, self.environment.height, grid_size):
            pygame.draw.line(self.screen, self.COLOR_GRID, (0, y),
                           (self.environment.width, y), 1)

    def _draw_robot(self, pose: Pose2D):
        """Draw robot as circle with direction indicator"""
        pos = self.environment.world_to_screen(pose.x, pose.y)
        radius = int(0.3 * self.environment.scale)  # 0.3m robot radius

        # Robot body
        pygame.draw.circle(self.screen, self.COLOR_ROBOT, pos, radius)
        pygame.draw.circle(self.screen, (255, 255, 255), pos, radius, 2)

        # Direction indicator
        end_x = pos[0] + int(radius * np.cos(pose.theta))
        end_y = pos[1] - int(radius * np.sin(pose.theta))
        pygame.draw.line(self.screen, (255, 255, 255), pos, (end_x, end_y), 3)

    def _draw_path(self, path: List[Waypoint]):
        """Draw planned path"""
        if len(path) < 2:
            return

        points = [self.environment.world_to_screen(wp.x, wp.y) for wp in path]
        pygame.draw.lines(self.screen, self.COLOR_PATH, False, points, 2)

        # Draw waypoints
        for point in points:
            pygame.draw.circle(self.screen, self.COLOR_PATH, point, 4)

    def _draw_sensors(self, pose: Pose2D, sensor_data: dict):
        """Draw sensor readings"""
        if 'lidar' in sensor_data:
            # Draw LIDAR rays (simplified - show a few rays)
            lidar = sensor_data['lidar']
            pos = self.environment.world_to_screen(pose.x, pose.y)

            for i in range(0, len(lidar.get('ranges', [])), 10):
                angle = lidar.get('angles', [])[i] + pose.theta
                range_val = lidar['ranges'][i]

                end_x = pos[0] + int(range_val * self.environment.scale * np.cos(angle))
                end_y = pos[1] - int(range_val * self.environment.scale * np.sin(angle))

                pygame.draw.line(self.screen, self.COLOR_SENSOR, pos, (end_x, end_y), 1)

    def _draw_info(self, info: dict):
        """Draw information overlay"""
        y_offset = 10
        for key, value in info.items():
            text = self.font.render(f"{key}: {value}", True, self.COLOR_TEXT)
            self.screen.blit(text, (10, y_offset))
            y_offset += 25

    def handle_events(self) -> bool:
        """
        Handle pygame events

        Returns:
            False if should quit, True otherwise
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click - add goal
                    wx, wy = self.environment.screen_to_world(*event.pos)
                    self.environment.add_goal(wx, wy)
                    logging.info(f"Added goal at ({wx:.2f}, {wy:.2f})")
                elif event.button == 3:  # Right click - add obstacle
                    wx, wy = self.environment.screen_to_world(*event.pos)
                    self.environment.add_obstacle(wx, wy, 0.5)
                    logging.info(f"Added obstacle at ({wx:.2f}, {wy:.2f})")

        return True


class SimulatorNode(Node):
    """Main simulator node"""

    def __init__(self, name: str, message_bus: MessageBus,
                 environment: SimulatedEnvironment, renderer: SimulatorRenderer):
        super().__init__(name, message_bus, rate_hz=30.0)
        self.environment = environment
        self.renderer = renderer
        self.localization = Localization()
        self.path_planner = PathPlanner(grid_size=(100, 100), resolution=0.1)

        # Robot state
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0
        self.current_path = []
        self.sensor_data = {}

    def on_start(self):
        """Initialize simulator"""
        # Set initial pose
        self.localization.set_pose(Pose2D(2.0, 2.0, 0.0))

        # Subscribe to control commands
        self.subscribe("control/velocity", self.on_velocity_command)

        # Add some default obstacles
        self.environment.add_obstacle(5.0, 5.0, 0.8)
        self.environment.add_obstacle(8.0, 3.0, 0.6)
        self.environment.add_obstacle(3.0, 8.0, 0.7)

        logging.info("Simulator initialized")

    def on_velocity_command(self, message: Message):
        """Handle velocity commands"""
        self.linear_velocity = message.data.get('linear', 0.0)
        self.angular_velocity = message.data.get('angular', 0.0)

    def update(self):
        """Update simulation"""
        # Handle pygame events
        if not self.renderer.handle_events():
            self.stop()
            return

        # Update robot pose
        dt = 1.0 / self.rate_hz
        pose = self.localization.update_velocity(self.linear_velocity,
                                                 self.angular_velocity, dt)

        # Check collision
        if self.environment.check_collision(pose.x, pose.y):
            logging.warning("Collision detected!")
            self.linear_velocity = 0.0
            self.angular_velocity = 0.0

        # Publish pose
        self.publish("robot/pose", {
            'x': pose.x,
            'y': pose.y,
            'theta': pose.theta
        })

        # Simulate LIDAR
        lidar_data = self._simulate_lidar(pose)
        self.sensor_data['lidar'] = lidar_data
        self.publish("sensors/lidar", lidar_data)

        # Render
        info = {
            'Position': f"({pose.x:.2f}, {pose.y:.2f})",
            'Heading': f"{np.degrees(pose.theta):.1f}°",
            'Linear Vel': f"{self.linear_velocity:.2f} m/s",
            'Angular Vel': f"{np.degrees(self.angular_velocity):.2f}°/s"
        }
        self.renderer.render(pose, self.current_path, self.sensor_data, info)

    def _simulate_lidar(self, pose: Pose2D, num_rays: int = 360,
                       max_range: float = 10.0) -> dict:
        """Simulate LIDAR sensor"""
        ranges = []
        angles = []

        for i in range(num_rays):
            angle = (i / num_rays) * 2 * np.pi - np.pi
            world_angle = angle + pose.theta

            # Cast ray
            range_val = max_range
            for ox, oy, orad in self.environment.obstacles:
                # Simplified ray-circle intersection
                dx = ox - pose.x
                dy = oy - pose.y
                # Distance to obstacle center
                dist = np.sqrt(dx**2 + dy**2)

                # Angle to obstacle
                obs_angle = np.arctan2(dy, dx)
                angle_diff = abs(obs_angle - world_angle)

                if angle_diff < 0.1 and dist < range_val:  # Simplified
                    range_val = max(0.1, dist - orad)

            ranges.append(range_val)
            angles.append(angle)

        return {'ranges': ranges, 'angles': angles}


def main():
    """Main simulation function"""
    setup_logging(level=logging.INFO)

    # Create environment and renderer
    environment = SimulatedEnvironment(width=800, height=600)
    renderer = SimulatorRenderer(environment)

    # Create message bus and node manager
    message_bus = MessageBus()
    node_manager = NodeManager(message_bus)

    # Create simulator node
    sim_node = SimulatorNode("simulator", message_bus, environment, renderer)
    node_manager.register_node(sim_node)

    # Start simulation
    logging.info("Starting robot simulator...")
    logging.info("Left click: Add goal | Right click: Add obstacle")
    node_manager.start_all()

    # Keep running until window closed
    try:
        while sim_node.is_running():
            import time
            time.sleep(0.1)
    except KeyboardInterrupt:
        logging.info("Interrupted by user")

    node_manager.stop_all()
    pygame.quit()


if __name__ == "__main__":
    main()
