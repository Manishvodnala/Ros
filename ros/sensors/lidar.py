"""
LIDAR sensor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import numpy as np
import logging

from .base_sensor import BaseSensor, SensorData

logger = logging.getLogger(__name__)


@dataclass
class LIDARData(SensorData):
    """LIDAR sensor data"""
    ranges: np.ndarray  # Distance measurements
    angles: np.ndarray  # Corresponding angles
    intensities: Optional[np.ndarray] = None  # Optional intensity values
    min_range: float = 0.0
    max_range: float = 100.0
    angle_min: float = -np.pi
    angle_max: float = np.pi

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'sensor_id': self.sensor_id,
            'num_points': len(self.ranges),
            'min_range': self.min_range,
            'max_range': self.max_range,
            'angle_min': self.angle_min,
            'angle_max': self.angle_max
        }

    def get_cartesian_points(self) -> np.ndarray:
        """
        Convert polar coordinates to Cartesian

        Returns:
            Array of [x, y] points
        """
        x = self.ranges * np.cos(self.angles)
        y = self.ranges * np.sin(self.angles)
        return np.column_stack((x, y))


class LIDAR(BaseSensor):
    """
    LIDAR sensor for distance measurement
    """

    def __init__(self, lidar_id: str, num_points: int = 360,
                 max_range: float = 10.0, scan_rate: float = 10.0):
        """
        Initialize LIDAR

        Args:
            lidar_id: Unique LIDAR identifier
            num_points: Number of scan points
            max_range: Maximum detection range in meters
            scan_rate: Scans per second
        """
        super().__init__(lidar_id, "lidar")
        self.num_points = num_points
        self.max_range = max_range
        self.min_range = 0.1
        self.scan_rate = scan_rate
        self.angle_min = -np.pi
        self.angle_max = np.pi

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the LIDAR"""
        success = super().initialize(config)

        if config:
            self.num_points = config.get('num_points', self.num_points)
            self.max_range = config.get('max_range', self.max_range)
            self.scan_rate = config.get('scan_rate', self.scan_rate)

        logger.info(f"LIDAR {self.device_id} initialized: {self.num_points} points, "
                   f"{self.max_range}m range @ {self.scan_rate}Hz")
        return success

    def read(self) -> LIDARData:
        """
        Perform a LIDAR scan

        Returns:
            LIDAR data with distance measurements
        """
        # Generate angles
        angles = np.linspace(self.angle_min, self.angle_max, self.num_points)

        # Simulated distance measurements (in real implementation, this would read from actual LIDAR)
        ranges = np.random.uniform(self.min_range, self.max_range, self.num_points)

        # Simulated intensities
        intensities = np.random.uniform(0, 1, self.num_points)

        self._reading_count += 1

        data = LIDARData(
            timestamp=None,
            sensor_id=self.device_id,
            data={'ranges': ranges, 'angles': angles},
            ranges=ranges,
            angles=angles,
            intensities=intensities,
            min_range=self.min_range,
            max_range=self.max_range,
            angle_min=self.angle_min,
            angle_max=self.angle_max
        )

        self._last_reading = data
        return data

    def filter_range(self, data: LIDARData, min_dist: float, max_dist: float) -> LIDARData:
        """
        Filter LIDAR data by distance range

        Args:
            data: LIDAR data to filter
            min_dist: Minimum distance
            max_dist: Maximum distance

        Returns:
            Filtered LIDAR data
        """
        mask = (data.ranges >= min_dist) & (data.ranges <= max_dist)
        return LIDARData(
            timestamp=data.timestamp,
            sensor_id=data.sensor_id,
            data=data.data,
            ranges=data.ranges[mask],
            angles=data.angles[mask],
            intensities=data.intensities[mask] if data.intensities is not None else None,
            min_range=min_dist,
            max_range=max_dist,
            angle_min=data.angle_min,
            angle_max=data.angle_max
        )
