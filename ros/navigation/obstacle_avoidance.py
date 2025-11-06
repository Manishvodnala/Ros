"""
Obstacle avoidance algorithms
"""
from typing import Tuple, List, Optional
import numpy as np
import logging

from .path_planner import Waypoint

logger = logging.getLogger(__name__)


class ObstacleAvoidance:
    """
    Real-time obstacle avoidance using various algorithms
    """

    def __init__(self, safety_distance: float = 0.5, max_speed: float = 1.0):
        """
        Initialize obstacle avoidance

        Args:
            safety_distance: Minimum safe distance from obstacles (meters)
            max_speed: Maximum allowed speed (m/s)
        """
        self.safety_distance = safety_distance
        self.max_speed = max_speed

        logger.info(f"ObstacleAvoidance initialized: safety={safety_distance}m, "
                   f"max_speed={max_speed}m/s")

    def compute_velocity_dwa(self, current_velocity: Tuple[float, float],
                            goal: Waypoint,
                            obstacles: List[Tuple[float, float]]) -> Tuple[float, float]:
        """
        Dynamic Window Approach for velocity calculation

        Args:
            current_velocity: Current (vx, vy) velocity
            goal: Goal waypoint
            obstacles: List of obstacle positions [(x, y), ...]

        Returns:
            Optimal (vx, vy) velocity
        """
        # Simplified DWA implementation
        best_velocity = current_velocity
        best_score = float('-inf')

        # Sample velocities in dynamic window
        vx_range = np.linspace(-self.max_speed, self.max_speed, 10)
        vy_range = np.linspace(-self.max_speed, self.max_speed, 10)

        for vx in vx_range:
            for vy in vy_range:
                # Check if velocity is safe
                score = self._evaluate_velocity((vx, vy), goal, obstacles)

                if score > best_score:
                    best_score = score
                    best_velocity = (vx, vy)

        return best_velocity

    def _evaluate_velocity(self, velocity: Tuple[float, float],
                          goal: Waypoint,
                          obstacles: List[Tuple[float, float]]) -> float:
        """
        Evaluate a velocity candidate

        Args:
            velocity: Velocity to evaluate
            goal: Goal waypoint
            obstacles: List of obstacles

        Returns:
            Score (higher is better)
        """
        vx, vy = velocity

        # Heading score (how well does it point to goal)
        heading_score = -(vx * goal.x + vy * goal.y)  # Simplified

        # Velocity score (prefer higher speeds)
        velocity_score = np.sqrt(vx**2 + vy**2)

        # Obstacle score (penalize if close to obstacles)
        obstacle_score = 0.0
        for ox, oy in obstacles:
            dist = np.sqrt((ox)**2 + (oy)**2)  # Distance from robot (assumed at origin)
            if dist < self.safety_distance:
                obstacle_score -= 100.0  # Heavy penalty
            else:
                obstacle_score += dist

        return heading_score + velocity_score + obstacle_score

    def potential_field(self, robot_pos: Waypoint, goal: Waypoint,
                       obstacles: List[Tuple[float, float]]) -> Tuple[float, float]:
        """
        Artificial potential field method

        Args:
            robot_pos: Current robot position
            goal: Goal waypoint
            obstacles: List of obstacle positions

        Returns:
            Force vector (fx, fy)
        """
        # Attractive force toward goal
        dx_goal = goal.x - robot_pos.x
        dy_goal = goal.y - robot_pos.y
        dist_goal = np.sqrt(dx_goal**2 + dy_goal**2)

        if dist_goal > 0:
            attractive_force = np.array([dx_goal / dist_goal, dy_goal / dist_goal])
        else:
            attractive_force = np.array([0.0, 0.0])

        # Repulsive force from obstacles
        repulsive_force = np.array([0.0, 0.0])

        for ox, oy in obstacles:
            dx_obs = robot_pos.x - ox
            dy_obs = robot_pos.y - oy
            dist_obs = np.sqrt(dx_obs**2 + dy_obs**2)

            if dist_obs < self.safety_distance and dist_obs > 0:
                # Repulsive force inversely proportional to distance
                magnitude = (self.safety_distance - dist_obs) / dist_obs
                repulsive_force += magnitude * np.array([dx_obs / dist_obs, dy_obs / dist_obs])

        # Combine forces
        total_force = attractive_force + repulsive_force

        # Normalize and scale by max speed
        force_magnitude = np.linalg.norm(total_force)
        if force_magnitude > 0:
            total_force = (total_force / force_magnitude) * self.max_speed

        return tuple(total_force)

    def vector_field_histogram(self, lidar_ranges: np.ndarray,
                               lidar_angles: np.ndarray,
                               goal_angle: float) -> float:
        """
        Vector Field Histogram for steering direction

        Args:
            lidar_ranges: LIDAR distance measurements
            lidar_angles: Corresponding angles
            goal_angle: Desired direction to goal

        Returns:
            Optimal steering angle
        """
        # Create histogram of obstacle density
        num_sectors = 36  # 10 degree sectors
        histogram = np.zeros(num_sectors)

        for range_val, angle in zip(lidar_ranges, lidar_angles):
            if range_val < self.safety_distance:
                sector = int((angle + np.pi) / (2 * np.pi) * num_sectors) % num_sectors
                histogram[sector] += 1.0 / (range_val + 0.1)  # Inverse distance weighting

        # Find sector closest to goal with low obstacle density
        threshold = np.mean(histogram) * 0.5
        goal_sector = int((goal_angle + np.pi) / (2 * np.pi) * num_sectors) % num_sectors

        best_sector = goal_sector
        min_diff = float('inf')

        for i in range(num_sectors):
            if histogram[i] < threshold:
                diff = abs(i - goal_sector)
                if diff > num_sectors / 2:
                    diff = num_sectors - diff

                if diff < min_diff:
                    min_diff = diff
                    best_sector = i

        # Convert sector back to angle
        optimal_angle = (best_sector / num_sectors) * 2 * np.pi - np.pi

        return optimal_angle
