"""
Mathematical utilities for robotics
"""
import numpy as np
from typing import Tuple


def clamp(value: float, min_value: float, max_value: float) -> float:
    """
    Clamp value between min and max

    Args:
        value: Value to clamp
        min_value: Minimum value
        max_value: Maximum value

    Returns:
        Clamped value
    """
    return max(min_value, min(max_value, value))


def normalize_angle(angle: float) -> float:
    """
    Normalize angle to [-pi, pi]

    Args:
        angle: Angle in radians

    Returns:
        Normalized angle
    """
    while angle > np.pi:
        angle -= 2 * np.pi
    while angle < -np.pi:
        angle += 2 * np.pi
    return angle


def quaternion_to_euler(w: float, x: float, y: float, z: float) -> Tuple[float, float, float]:
    """
    Convert quaternion to Euler angles (roll, pitch, yaw)

    Args:
        w, x, y, z: Quaternion components

    Returns:
        (roll, pitch, yaw) in radians
    """
    # Roll (x-axis rotation)
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = np.arctan2(sinr_cosp, cosr_cosp)

    # Pitch (y-axis rotation)
    sinp = 2.0 * (w * y - z * x)
    if abs(sinp) >= 1:
        pitch = np.copysign(np.pi / 2, sinp)  # Use 90 degrees if out of range
    else:
        pitch = np.arcsin(sinp)

    # Yaw (z-axis rotation)
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = np.arctan2(siny_cosp, cosy_cosp)

    return (roll, pitch, yaw)


def euler_to_quaternion(roll: float, pitch: float, yaw: float) -> Tuple[float, float, float, float]:
    """
    Convert Euler angles to quaternion

    Args:
        roll: Roll angle in radians
        pitch: Pitch angle in radians
        yaw: Yaw angle in radians

    Returns:
        (w, x, y, z) quaternion
    """
    cy = np.cos(yaw * 0.5)
    sy = np.sin(yaw * 0.5)
    cp = np.cos(pitch * 0.5)
    sp = np.sin(pitch * 0.5)
    cr = np.cos(roll * 0.5)
    sr = np.sin(roll * 0.5)

    w = cr * cp * cy + sr * sp * sy
    x = sr * cp * cy - cr * sp * sy
    y = cr * sp * cy + sr * cp * sy
    z = cr * cp * sy - sr * sp * cy

    return (w, x, y, z)


def rotation_matrix_2d(angle: float) -> np.ndarray:
    """
    Create 2D rotation matrix

    Args:
        angle: Rotation angle in radians

    Returns:
        2x2 rotation matrix
    """
    c = np.cos(angle)
    s = np.sin(angle)
    return np.array([[c, -s], [s, c]])


def transform_point_2d(point: Tuple[float, float], translation: Tuple[float, float],
                      rotation: float) -> Tuple[float, float]:
    """
    Transform a 2D point

    Args:
        point: (x, y) point
        translation: (tx, ty) translation
        rotation: Rotation angle in radians

    Returns:
        Transformed (x, y) point
    """
    # Rotate
    rot_matrix = rotation_matrix_2d(rotation)
    rotated = rot_matrix @ np.array(point)

    # Translate
    transformed = rotated + np.array(translation)

    return tuple(transformed)


def distance_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between two 2D points

    Args:
        p1: First point (x, y)
        p2: Second point (x, y)

    Returns:
        Distance
    """
    return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def angle_between_points(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """
    Calculate angle from p1 to p2

    Args:
        p1: First point (x, y)
        p2: Second point (x, y)

    Returns:
        Angle in radians
    """
    return np.arctan2(p2[1] - p1[1], p2[0] - p1[0])


def linear_interpolate(a: float, b: float, t: float) -> float:
    """
    Linear interpolation between a and b

    Args:
        a: Start value
        b: End value
        t: Interpolation parameter [0, 1]

    Returns:
        Interpolated value
    """
    return a + (b - a) * clamp(t, 0.0, 1.0)


def moving_average(values: list, window_size: int) -> float:
    """
    Calculate moving average

    Args:
        values: List of values
        window_size: Window size for average

    Returns:
        Moving average
    """
    if not values:
        return 0.0

    window = values[-window_size:] if len(values) >= window_size else values
    return sum(window) / len(window)
