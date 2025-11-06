"""
Base actuator class
"""
from abc import abstractmethod
from dataclasses import dataclass
from typing import Any, Optional, Dict
import time

from ros.hal.device import Device, DeviceStatus


@dataclass
class ActuatorCommand:
    """Base class for actuator commands"""
    timestamp: float
    actuator_id: str
    command_type: str
    value: Any

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


class BaseActuator(Device):
    """
    Base class for all actuators
    """

    def __init__(self, actuator_id: str, actuator_type: str):
        """
        Initialize an actuator

        Args:
            actuator_id: Unique actuator identifier
            actuator_type: Type of actuator
        """
        super().__init__(actuator_id, "actuator")
        self.actuator_type = actuator_type
        self._last_command: Optional[ActuatorCommand] = None
        self._command_count = 0
        self._current_value: Any = 0

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """
        Initialize the actuator

        Args:
            config: Actuator configuration

        Returns:
            True if initialization successful
        """
        if config:
            self._config.update(config)

        self.status = DeviceStatus.READY
        return True

    def read(self) -> Any:
        """
        Read current actuator state

        Returns:
            Current actuator value/state
        """
        return self._current_value

    @abstractmethod
    def write(self, command: ActuatorCommand) -> bool:
        """
        Send command to actuator

        Args:
            command: Command to execute

        Returns:
            True if command executed successfully
        """
        pass

    def get_last_command(self) -> Optional[ActuatorCommand]:
        """Get the last command sent"""
        return self._last_command

    def get_command_count(self) -> int:
        """Get total number of commands executed"""
        return self._command_count

    def stop(self) -> bool:
        """
        Stop the actuator (set to neutral/zero state)

        Returns:
            True if stopped successfully
        """
        return True

    def shutdown(self) -> None:
        """Shutdown the actuator"""
        self.stop()
        self.status = DeviceStatus.DISCONNECTED
