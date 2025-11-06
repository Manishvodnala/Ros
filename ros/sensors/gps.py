"""
GPS sensor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging

from .base_sensor import BaseSensor, SensorData

logger = logging.getLogger(__name__)


@dataclass
class GPSData(SensorData):
    """GPS sensor data"""
    latitude: float   # Degrees
    longitude: float  # Degrees
    altitude: float   # Meters above sea level
    speed: float      # Speed in m/s
    heading: float    # Heading in degrees (0-360)
    satellites: int   # Number of satellites in view
    hdop: float       # Horizontal dilution of precision
    fix_quality: int  # 0=no fix, 1=GPS, 2=DGPS, etc.

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'sensor_id': self.sensor_id,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'altitude': self.altitude,
            'speed': self.speed,
            'heading': self.heading,
            'satellites': self.satellites,
            'hdop': self.hdop,
            'fix_quality': self.fix_quality
        }


class GPS(BaseSensor):
    """
    GPS sensor for position tracking
    """

    def __init__(self, gps_id: str, update_rate: float = 1.0):
        """
        Initialize GPS

        Args:
            gps_id: Unique GPS identifier
            update_rate: Update rate in Hz
        """
        super().__init__(gps_id, "gps")
        self.update_rate = update_rate
        self._latitude = 0.0
        self._longitude = 0.0
        self._altitude = 0.0

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the GPS"""
        success = super().initialize(config)

        if config:
            self.update_rate = config.get('update_rate', self.update_rate)
            self._latitude = config.get('initial_latitude', self._latitude)
            self._longitude = config.get('initial_longitude', self._longitude)
            self._altitude = config.get('initial_altitude', self._altitude)

        logger.info(f"GPS {self.device_id} initialized: {self.update_rate}Hz")
        return success

    def read(self) -> GPSData:
        """
        Read GPS data

        Returns:
            GPS data with position information
        """
        # Simulated GPS readings (in real implementation, read from actual GPS)
        import numpy as np

        # Add small random variations to simulate movement
        self._latitude += np.random.randn() * 0.00001
        self._longitude += np.random.randn() * 0.00001
        self._altitude += np.random.randn() * 0.5

        speed = np.random.uniform(0, 5)  # m/s
        heading = np.random.uniform(0, 360)  # degrees
        satellites = np.random.randint(4, 12)
        hdop = np.random.uniform(0.5, 2.0)
        fix_quality = 1 if satellites >= 4 else 0

        self._reading_count += 1

        data = GPSData(
            timestamp=None,
            sensor_id=self.device_id,
            data={'lat': self._latitude, 'lon': self._longitude},
            latitude=self._latitude,
            longitude=self._longitude,
            altitude=self._altitude,
            speed=speed,
            heading=heading,
            satellites=satellites,
            hdop=hdop,
            fix_quality=fix_quality
        )

        self._last_reading = data
        return data

    def set_position(self, latitude: float, longitude: float, altitude: float = 0.0) -> None:
        """
        Set GPS position (useful for simulation)

        Args:
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            altitude: Altitude in meters
        """
        self._latitude = latitude
        self._longitude = longitude
        self._altitude = altitude

    def get_distance_to(self, latitude: float, longitude: float) -> float:
        """
        Calculate distance to another position using Haversine formula

        Args:
            latitude: Target latitude
            longitude: Target longitude

        Returns:
            Distance in meters
        """
        import numpy as np

        R = 6371000  # Earth radius in meters

        lat1 = np.radians(self._latitude)
        lat2 = np.radians(latitude)
        dlat = np.radians(latitude - self._latitude)
        dlon = np.radians(longitude - self._longitude)

        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))

        return R * c
