"""
Wheel actuator - combines motor with wheel geometry
"""
from typing import Optional, Dict, Any
import logging

from .motor import Motor, MotorCommand

logger = logging.getLogger(__name__)


class Wheel(Motor):
    """
    Wheel actuator - motor with wheel-specific properties
    """

    def __init__(self, wheel_id: str, wheel_radius: float = 0.05,
                 max_rpm: float = 300.0, has_encoder: bool = True):
        """
        Initialize wheel

        Args:
            wheel_id: Unique wheel identifier
            wheel_radius: Wheel radius in meters
            max_rpm: Maximum RPM
            has_encoder: Whether wheel has an encoder
        """
        super().__init__(wheel_id, max_rpm, has_encoder)
        self.wheel_radius = wheel_radius
        self.actuator_type = "wheel"

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the wheel"""
        success = super().initialize(config)

        if config:
            self.wheel_radius = config.get('wheel_radius', self.wheel_radius)

        logger.info(f"Wheel {self.device_id} initialized: radius={self.wheel_radius}m")
        return success

    def set_velocity(self, velocity: float) -> bool:
        """
        Set wheel linear velocity

        Args:
            velocity: Linear velocity in m/s

        Returns:
            True if successful
        """
        # Convert linear velocity to RPM
        # v = ω * r  =>  ω = v / r  (rad/s)
        # RPM = ω * 60 / (2π)
        import math

        angular_velocity = velocity / self.wheel_radius  # rad/s
        rpm = angular_velocity * 60.0 / (2.0 * math.pi)

        command = MotorCommand(
            timestamp=None,
            actuator_id=self.device_id,
            command_type="set_velocity",
            speed=rpm,
            mode="rpm"
        )
        return self.write(command)

    def get_velocity(self) -> float:
        """
        Get current linear velocity

        Returns:
            Linear velocity in m/s
        """
        import math

        # Convert RPM to linear velocity
        # RPM => ω (rad/s) => v = ω * r
        angular_velocity = self._current_rpm * 2.0 * math.pi / 60.0  # rad/s
        return angular_velocity * self.wheel_radius  # m/s

    def get_distance_traveled(self) -> float:
        """
        Get distance traveled based on encoder

        Returns:
            Distance in meters
        """
        import math

        if not self.has_encoder:
            logger.warning(f"Wheel {self.device_id} does not have an encoder")
            return 0.0

        # Distance = revolutions * circumference
        circumference = 2.0 * math.pi * self.wheel_radius
        return self._encoder_position * circumference
