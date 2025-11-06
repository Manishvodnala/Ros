"""
IMU (Inertial Measurement Unit) sensor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import numpy as np
import logging

from .base_sensor import BaseSensor, SensorData

logger = logging.getLogger(__name__)


@dataclass
class IMUData(SensorData):
    """IMU sensor data"""
    acceleration: np.ndarray  # Linear acceleration [x, y, z] in m/s^2
    gyroscope: np.ndarray     # Angular velocity [x, y, z] in rad/s
    magnetometer: Optional[np.ndarray] = None  # Magnetic field [x, y, z] in µT
    orientation: Optional[np.ndarray] = None   # Quaternion [w, x, y, z]
    temperature: Optional[float] = None        # Temperature in Celsius

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        result = {
            'timestamp': self.timestamp,
            'sensor_id': self.sensor_id,
            'acceleration': self.acceleration.tolist(),
            'gyroscope': self.gyroscope.tolist(),
        }
        if self.magnetometer is not None:
            result['magnetometer'] = self.magnetometer.tolist()
        if self.orientation is not None:
            result['orientation'] = self.orientation.tolist()
        if self.temperature is not None:
            result['temperature'] = self.temperature
        return result

    def get_roll_pitch_yaw(self) -> Optional[np.ndarray]:
        """
        Calculate roll, pitch, yaw from quaternion orientation

        Returns:
            Array of [roll, pitch, yaw] in radians, or None if no orientation
        """
        if self.orientation is None:
            return None

        w, x, y, z = self.orientation

        # Roll (x-axis rotation)
        roll = np.arctan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))

        # Pitch (y-axis rotation)
        pitch = np.arcsin(2.0 * (w * y - z * x))

        # Yaw (z-axis rotation)
        yaw = np.arctan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))

        return np.array([roll, pitch, yaw])


class IMU(BaseSensor):
    """
    IMU sensor for motion tracking
    """

    def __init__(self, imu_id: str, sample_rate: float = 100.0):
        """
        Initialize IMU

        Args:
            imu_id: Unique IMU identifier
            sample_rate: Sampling rate in Hz
        """
        super().__init__(imu_id, "imu")
        self.sample_rate = sample_rate
        self.has_magnetometer = True
        self.has_temperature = True

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the IMU"""
        success = super().initialize(config)

        if config:
            self.sample_rate = config.get('sample_rate', self.sample_rate)
            self.has_magnetometer = config.get('has_magnetometer', self.has_magnetometer)
            self.has_temperature = config.get('has_temperature', self.has_temperature)

        logger.info(f"IMU {self.device_id} initialized: {self.sample_rate}Hz")
        return success

    def read(self) -> IMUData:
        """
        Read IMU data

        Returns:
            IMU data with acceleration, gyroscope, and optional magnetometer/orientation
        """
        # Simulated IMU readings (in real implementation, read from actual IMU)
        acceleration = np.random.randn(3) * 0.1 + np.array([0, 0, 9.81])  # m/s^2
        gyroscope = np.random.randn(3) * 0.01  # rad/s

        magnetometer = None
        if self.has_magnetometer:
            magnetometer = np.random.randn(3) * 5 + np.array([20, 0, -40])  # µT

        # Calculate orientation (simplified - in real implementation use sensor fusion)
        orientation = self._calculate_orientation(acceleration, magnetometer)

        temperature = None
        if self.has_temperature:
            temperature = 25.0 + np.random.randn() * 2.0  # Celsius

        self._reading_count += 1

        data = IMUData(
            timestamp=None,
            sensor_id=self.device_id,
            data={'acceleration': acceleration, 'gyroscope': gyroscope},
            acceleration=acceleration,
            gyroscope=gyroscope,
            magnetometer=magnetometer,
            orientation=orientation,
            temperature=temperature
        )

        self._last_reading = data
        return data

    def _calculate_orientation(self, acceleration: np.ndarray,
                              magnetometer: Optional[np.ndarray]) -> np.ndarray:
        """
        Calculate orientation quaternion from sensor data
        Simplified implementation - real systems use Kalman filters or complementary filters

        Args:
            acceleration: Acceleration vector
            magnetometer: Magnetometer vector

        Returns:
            Quaternion [w, x, y, z]
        """
        # Simplified: just return identity quaternion
        # In real implementation, use sensor fusion algorithms
        return np.array([1.0, 0.0, 0.0, 0.0])

    def calibrate(self) -> bool:
        """
        Calibrate the IMU
        In real implementation, this would perform bias calibration

        Returns:
            True if calibration successful
        """
        logger.info(f"Calibrating IMU {self.device_id}...")
        # Perform calibration
        logger.info(f"IMU {self.device_id} calibration complete")
        return True
