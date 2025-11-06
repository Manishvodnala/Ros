"""
Ultrasonic sensor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import numpy as np
import logging

from .base_sensor import BaseSensor, SensorData

logger = logging.getLogger(__name__)


@dataclass
class UltrasonicData(SensorData):
    """Ultrasonic sensor data"""
    distance: float  # Distance in meters
    confidence: float  # Confidence level (0-1)
    min_range: float = 0.02  # Minimum detection range in meters
    max_range: float = 4.0   # Maximum detection range in meters

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'sensor_id': self.sensor_id,
            'distance': self.distance,
            'confidence': self.confidence,
            'min_range': self.min_range,
            'max_range': self.max_range
        }

    def is_valid(self) -> bool:
        """Check if reading is valid"""
        return self.min_range <= self.distance <= self.max_range


class Ultrasonic(BaseSensor):
    """
    Ultrasonic distance sensor
    """

    def __init__(self, sensor_id: str, min_range: float = 0.02,
                 max_range: float = 4.0, sample_rate: float = 20.0):
        """
        Initialize ultrasonic sensor

        Args:
            sensor_id: Unique sensor identifier
            min_range: Minimum detection range in meters
            max_range: Maximum detection range in meters
            sample_rate: Sampling rate in Hz
        """
        super().__init__(sensor_id, "ultrasonic")
        self.min_range = min_range
        self.max_range = max_range
        self.sample_rate = sample_rate

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the ultrasonic sensor"""
        success = super().initialize(config)

        if config:
            self.min_range = config.get('min_range', self.min_range)
            self.max_range = config.get('max_range', self.max_range)
            self.sample_rate = config.get('sample_rate', self.sample_rate)

        logger.info(f"Ultrasonic sensor {self.device_id} initialized: "
                   f"{self.min_range}m - {self.max_range}m @ {self.sample_rate}Hz")
        return success

    def read(self) -> UltrasonicData:
        """
        Read distance from ultrasonic sensor

        Returns:
            Ultrasonic data with distance measurement
        """
        # Simulated distance reading (in real implementation, trigger ultrasonic pulse)
        distance = np.random.uniform(self.min_range, self.max_range)

        # Confidence decreases with distance
        confidence = 1.0 - (distance - self.min_range) / (self.max_range - self.min_range)
        confidence = max(0.0, min(1.0, confidence + np.random.uniform(-0.1, 0.1)))

        self._reading_count += 1

        data = UltrasonicData(
            timestamp=None,
            sensor_id=self.device_id,
            data={'distance': distance},
            distance=distance,
            confidence=confidence,
            min_range=self.min_range,
            max_range=self.max_range
        )

        self._last_reading = data
        return data

    def read_multiple(self, num_samples: int = 5) -> UltrasonicData:
        """
        Take multiple readings and return median (more reliable)

        Args:
            num_samples: Number of samples to take

        Returns:
            Ultrasonic data with median distance
        """
        distances = []
        confidences = []

        for _ in range(num_samples):
            reading = self.read()
            distances.append(reading.distance)
            confidences.append(reading.confidence)

        median_distance = float(np.median(distances))
        avg_confidence = float(np.mean(confidences))

        return UltrasonicData(
            timestamp=None,
            sensor_id=self.device_id,
            data={'distance': median_distance},
            distance=median_distance,
            confidence=avg_confidence,
            min_range=self.min_range,
            max_range=self.max_range
        )
