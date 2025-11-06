"""
Servo motor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import logging

from .base_actuator import BaseActuator, ActuatorCommand

logger = logging.getLogger(__name__)


@dataclass
class ServoCommand(ActuatorCommand):
    """Servo control command"""
    angle: float  # Target angle in degrees
    speed: Optional[float] = None  # Optional speed control

    def __post_init__(self):
        super().__post_init__()
        self.value = self.angle


class Servo(BaseActuator):
    """
    Servo motor controller
    """

    def __init__(self, servo_id: str, min_angle: float = 0.0,
                 max_angle: float = 180.0, default_speed: float = 60.0):
        """
        Initialize servo

        Args:
            servo_id: Unique servo identifier
            min_angle: Minimum angle in degrees
            max_angle: Maximum angle in degrees
            default_speed: Default movement speed in degrees/second
        """
        super().__init__(servo_id, "servo")
        self.min_angle = min_angle
        self.max_angle = max_angle
        self.default_speed = default_speed
        self._current_angle = (min_angle + max_angle) / 2.0
        self._target_angle = self._current_angle

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the servo"""
        success = super().initialize(config)

        if config:
            self.min_angle = config.get('min_angle', self.min_angle)
            self.max_angle = config.get('max_angle', self.max_angle)
            self.default_speed = config.get('default_speed', self.default_speed)
            center_angle = config.get('center_angle', (self.min_angle + self.max_angle) / 2.0)
            self._current_angle = center_angle
            self._target_angle = center_angle

        logger.info(f"Servo {self.device_id} initialized: "
                   f"range=[{self.min_angle}°, {self.max_angle}°], speed={self.default_speed}°/s")
        return success

    def write(self, command: ServoCommand) -> bool:
        """
        Send command to servo

        Args:
            command: Servo command

        Returns:
            True if command executed successfully
        """
        from ros.hal.device import DeviceStatus

        if self.status != DeviceStatus.READY:
            logger.warning(f"Servo {self.device_id} not ready")
            return False

        # Clamp angle to valid range
        target_angle = max(self.min_angle, min(self.max_angle, command.angle))

        if target_angle != command.angle:
            logger.warning(f"Servo {self.device_id} angle {command.angle}° clamped to {target_angle}°")

        self._target_angle = target_angle
        self._current_angle = target_angle  # In real implementation, this would move gradually
        self._current_value = self._current_angle

        self._last_command = command
        self._command_count += 1

        logger.debug(f"Servo {self.device_id} moved to {self._current_angle:.1f}°")
        return True

    def set_angle(self, angle: float, speed: Optional[float] = None) -> bool:
        """
        Convenience method to set servo angle

        Args:
            angle: Target angle in degrees
            speed: Optional movement speed

        Returns:
            True if successful
        """
        command = ServoCommand(
            timestamp=None,
            actuator_id=self.device_id,
            command_type="set_angle",
            angle=angle,
            speed=speed
        )
        return self.write(command)

    def get_angle(self) -> float:
        """Get current servo angle"""
        return self._current_angle

    def get_target_angle(self) -> float:
        """Get target angle"""
        return self._target_angle

    def center(self) -> bool:
        """
        Move servo to center position

        Returns:
            True if successful
        """
        center_angle = (self.min_angle + self.max_angle) / 2.0
        return self.set_angle(center_angle)

    def stop(self) -> bool:
        """
        Stop servo movement (hold current position)

        Returns:
            True if successful
        """
        self._target_angle = self._current_angle
        return True

    def is_at_target(self, tolerance: float = 1.0) -> bool:
        """
        Check if servo has reached target angle

        Args:
            tolerance: Angle tolerance in degrees

        Returns:
            True if at target
        """
        return abs(self._current_angle - self._target_angle) <= tolerance
