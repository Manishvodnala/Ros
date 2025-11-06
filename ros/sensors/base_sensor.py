"""
Base sensor class
"""
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any, Optional, Dict
import time

from ros.hal.device import Device, DeviceStatus


@dataclass
class SensorData:
    """Base class for sensor data"""
    timestamp: float
    sensor_id: str
    data: Any

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


class BaseSensor(Device):
    """
    Base class for all sensors
    """

    def __init__(self, sensor_id: str, sensor_type: str):
        """
        Initialize a sensor

        Args:
            sensor_id: Unique sensor identifier
            sensor_type: Type of sensor
        """
        super().__init__(sensor_id, "sensor")
        self.sensor_type = sensor_type
        self._last_reading: Optional[SensorData] = None
        self._reading_count = 0

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """
        Initialize the sensor

        Args:
            config: Sensor configuration

        Returns:
            True if initialization successful
        """
        if config:
            self._config.update(config)

        self.status = DeviceStatus.READY
        return True

    @abstractmethod
    def read(self) -> SensorData:
        """
        Read data from sensor

        Returns:
            Sensor data
        """
        pass

    def write(self, data: Any) -> bool:
        """Sensors typically don't support write operations"""
        return False

    def get_last_reading(self) -> Optional[SensorData]:
        """Get the last sensor reading"""
        return self._last_reading

    def get_reading_count(self) -> int:
        """Get total number of readings taken"""
        return self._reading_count

    def shutdown(self) -> None:
        """Shutdown the sensor"""
        self.status = DeviceStatus.DISCONNECTED
