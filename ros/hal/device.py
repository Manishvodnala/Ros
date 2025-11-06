"""
Base device interface for hardware abstraction
"""
from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DeviceStatus(Enum):
    """Device status states"""
    UNINITIALIZED = "uninitialized"
    READY = "ready"
    RUNNING = "running"
    ERROR = "error"
    DISCONNECTED = "disconnected"


class Device(ABC):
    """
    Base class for all hardware devices

    Provides a unified interface for hardware components
    """

    def __init__(self, device_id: str, device_type: str):
        """
        Initialize a device

        Args:
            device_id: Unique identifier for this device
            device_type: Type of device (e.g., 'sensor', 'actuator')
        """
        self.device_id = device_id
        self.device_type = device_type
        self.status = DeviceStatus.UNINITIALIZED
        self._config: Dict[str, Any] = {}

    @abstractmethod
    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """
        Initialize the device

        Args:
            config: Device configuration

        Returns:
            True if initialization successful
        """
        pass

    @abstractmethod
    def read(self) -> Any:
        """
        Read data from the device

        Returns:
            Device data
        """
        pass

    @abstractmethod
    def write(self, data: Any) -> bool:
        """
        Write data to the device

        Args:
            data: Data to write

        Returns:
            True if write successful
        """
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Shutdown the device"""
        pass

    def get_status(self) -> DeviceStatus:
        """Get current device status"""
        return self.status

    def get_info(self) -> Dict[str, Any]:
        """Get device information"""
        return {
            'device_id': self.device_id,
            'device_type': self.device_type,
            'status': self.status.value,
            'config': self._config
        }

    def configure(self, config: Dict[str, Any]) -> bool:
        """
        Configure the device

        Args:
            config: Configuration parameters

        Returns:
            True if configuration successful
        """
        self._config.update(config)
        return True

    def reset(self) -> bool:
        """
        Reset the device to initial state

        Returns:
            True if reset successful
        """
        logger.info(f"Resetting device {self.device_id}")
        self.shutdown()
        return self.initialize(self._config)
