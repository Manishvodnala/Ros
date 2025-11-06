"""
Motor actuator implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging

from .base_actuator import BaseActuator, ActuatorCommand

logger = logging.getLogger(__name__)


@dataclass
class MotorCommand(ActuatorCommand):
    """Motor control command"""
    speed: float  # Speed value (-1.0 to 1.0, or RPM depending on mode)
    mode: str = "normalized"  # "normalized", "rpm", "velocity"

    def __post_init__(self):
        super().__post_init__()
        self.value = self.speed


class Motor(BaseActuator):
    """
    DC Motor controller
    """

    def __init__(self, motor_id: str, max_rpm: float = 6000.0,
                 has_encoder: bool = False):
        """
        Initialize motor

        Args:
            motor_id: Unique motor identifier
            max_rpm: Maximum RPM
            has_encoder: Whether motor has an encoder for feedback
        """
        super().__init__(motor_id, "motor")
        self.max_rpm = max_rpm
        self.has_encoder = has_encoder
        self._current_speed = 0.0
        self._current_rpm = 0.0
        self._encoder_position = 0.0
        self._target_speed = 0.0

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the motor"""
        success = super().initialize(config)

        if config:
            self.max_rpm = config.get('max_rpm', self.max_rpm)
            self.has_encoder = config.get('has_encoder', self.has_encoder)

        logger.info(f"Motor {self.device_id} initialized: max_rpm={self.max_rpm}, "
                   f"encoder={self.has_encoder}")
        return success

    def write(self, command: MotorCommand) -> bool:
        """
        Send command to motor

        Args:
            command: Motor command

        Returns:
            True if command executed successfully
        """
        if self.status != DeviceStatus.READY:
            logger.warning(f"Motor {self.device_id} not ready")
            return False

        self._last_command = command
        self._command_count += 1

        if command.mode == "normalized":
            # Speed is normalized between -1.0 and 1.0
            self._target_speed = max(-1.0, min(1.0, command.speed))
            self._current_rpm = self._target_speed * self.max_rpm
        elif command.mode == "rpm":
            # Direct RPM control
            self._current_rpm = max(-self.max_rpm, min(self.max_rpm, command.speed))
            self._target_speed = self._current_rpm / self.max_rpm
        else:
            logger.warning(f"Unknown motor control mode: {command.mode}")
            return False

        self._current_speed = self._target_speed
        self._current_value = self._current_speed

        logger.debug(f"Motor {self.device_id} set to speed={self._current_speed:.2f}, "
                    f"rpm={self._current_rpm:.0f}")
        return True

    def set_speed(self, speed: float, mode: str = "normalized") -> bool:
        """
        Convenience method to set motor speed

        Args:
            speed: Speed value
            mode: Control mode

        Returns:
            True if successful
        """
        command = MotorCommand(
            timestamp=None,
            actuator_id=self.device_id,
            command_type="set_speed",
            speed=speed,
            mode=mode
        )
        return self.write(command)

    def stop(self) -> bool:
        """Stop the motor"""
        return self.set_speed(0.0)

    def get_rpm(self) -> float:
        """Get current RPM"""
        return self._current_rpm

    def get_speed(self) -> float:
        """Get current normalized speed"""
        return self._current_speed

    def get_encoder_position(self) -> float:
        """
        Get encoder position (if available)

        Returns:
            Encoder position in revolutions
        """
        if not self.has_encoder:
            logger.warning(f"Motor {self.device_id} does not have an encoder")
            return 0.0

        # In real implementation, read from actual encoder
        # For simulation, approximate based on speed and time
        return self._encoder_position

    def reset_encoder(self) -> bool:
        """
        Reset encoder position to zero

        Returns:
            True if successful
        """
        if not self.has_encoder:
            return False

        self._encoder_position = 0.0
        logger.info(f"Motor {self.device_id} encoder reset")
        return True


# Import at end to avoid circular import
from ros.hal.device import DeviceStatus
