"""
Robot localization algorithms
"""
from dataclasses import dataclass
from typing import Tuple, Optional
import numpy as np
import logging

logger = logging.getLogger(__name__)


@dataclass
class Pose2D:
    """2D pose (position + orientation)"""
    x: float  # meters
    y: float  # meters
    theta: float  # radians

    def to_tuple(self) -> Tuple[float, float, float]:
        """Convert to tuple"""
        return (self.x, self.y, self.theta)

    def distance_to(self, other: 'Pose2D') -> float:
        """Calculate distance to another pose"""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)


class Localization:
    """
    Robot localization using various methods
    """

    def __init__(self):
        """Initialize localization"""
        self.current_pose = Pose2D(0.0, 0.0, 0.0)
        self.covariance = np.eye(3) * 0.1  # Uncertainty matrix

        logger.info("Localization initialized")

    def update_odometry(self, delta_left: float, delta_right: float,
                       wheelbase: float) -> Pose2D:
        """
        Update pose using wheel odometry

        Args:
            delta_left: Left wheel displacement (meters)
            delta_right: Right wheel displacement (meters)
            wheelbase: Distance between wheels (meters)

        Returns:
            Updated pose
        """
        # Calculate forward and angular displacement
        delta_s = (delta_left + delta_right) / 2.0
        delta_theta = (delta_right - delta_left) / wheelbase

        # Update pose
        if abs(delta_theta) < 1e-6:
            # Straight line motion
            self.current_pose.x += delta_s * np.cos(self.current_pose.theta)
            self.current_pose.y += delta_s * np.sin(self.current_pose.theta)
        else:
            # Arc motion
            radius = delta_s / delta_theta
            self.current_pose.x += radius * (np.sin(self.current_pose.theta + delta_theta) -
                                            np.sin(self.current_pose.theta))
            self.current_pose.y += radius * (-np.cos(self.current_pose.theta + delta_theta) +
                                            np.cos(self.current_pose.theta))
            self.current_pose.theta += delta_theta

        # Normalize angle
        self.current_pose.theta = self._normalize_angle(self.current_pose.theta)

        return self.current_pose

    def update_velocity(self, linear_vel: float, angular_vel: float,
                       dt: float) -> Pose2D:
        """
        Update pose using velocity model

        Args:
            linear_vel: Linear velocity (m/s)
            angular_vel: Angular velocity (rad/s)
            dt: Time step (seconds)

        Returns:
            Updated pose
        """
        # Update pose
        if abs(angular_vel) < 1e-6:
            # Straight line motion
            self.current_pose.x += linear_vel * dt * np.cos(self.current_pose.theta)
            self.current_pose.y += linear_vel * dt * np.sin(self.current_pose.theta)
        else:
            # Arc motion
            radius = linear_vel / angular_vel
            delta_theta = angular_vel * dt

            self.current_pose.x += radius * (np.sin(self.current_pose.theta + delta_theta) -
                                            np.sin(self.current_pose.theta))
            self.current_pose.y += radius * (-np.cos(self.current_pose.theta + delta_theta) +
                                            np.cos(self.current_pose.theta))
            self.current_pose.theta += delta_theta

        # Normalize angle
        self.current_pose.theta = self._normalize_angle(self.current_pose.theta)

        return self.current_pose

    def kalman_filter_update(self, measurement: Pose2D,
                            measurement_covariance: np.ndarray) -> Pose2D:
        """
        Kalman filter update with measurement

        Args:
            measurement: Measured pose
            measurement_covariance: Measurement uncertainty

        Returns:
            Updated pose
        """
        # Simplified Kalman filter
        # K = P * H^T * (H * P * H^T + R)^-1
        H = np.eye(3)  # Measurement matrix
        S = self.covariance + measurement_covariance  # Innovation covariance
        K = self.covariance @ np.linalg.inv(S)  # Kalman gain

        # Update state
        innovation = np.array([
            measurement.x - self.current_pose.x,
            measurement.y - self.current_pose.y,
            self._normalize_angle(measurement.theta - self.current_pose.theta)
        ])

        update = K @ innovation

        self.current_pose.x += update[0]
        self.current_pose.y += update[1]
        self.current_pose.theta += update[2]
        self.current_pose.theta = self._normalize_angle(self.current_pose.theta)

        # Update covariance
        self.covariance = (np.eye(3) - K @ H) @ self.covariance

        return self.current_pose

    def get_pose(self) -> Pose2D:
        """Get current pose estimate"""
        return self.current_pose

    def set_pose(self, pose: Pose2D) -> None:
        """Set pose (useful for initialization or reset)"""
        self.current_pose = pose
        logger.info(f"Pose set to: {pose}")

    def get_uncertainty(self) -> np.ndarray:
        """Get current pose uncertainty (covariance matrix)"""
        return self.covariance

    def _normalize_angle(self, angle: float) -> float:
        """Normalize angle to [-pi, pi]"""
        while angle > np.pi:
            angle -= 2 * np.pi
        while angle < -np.pi:
            angle += 2 * np.pi
        return angle
