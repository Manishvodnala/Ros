"""
Camera sensor implementation
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
import numpy as np
import logging

from .base_sensor import BaseSensor, SensorData

logger = logging.getLogger(__name__)


@dataclass
class CameraData(SensorData):
    """Camera sensor data"""
    image: np.ndarray  # Image data as numpy array
    width: int
    height: int
    channels: int
    format: str = "RGB"  # RGB, BGR, GRAY, etc.

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp,
            'sensor_id': self.sensor_id,
            'width': self.width,
            'height': self.height,
            'channels': self.channels,
            'format': self.format,
            'image_shape': self.image.shape
        }


class Camera(BaseSensor):
    """
    Camera sensor for image capture
    """

    def __init__(self, camera_id: str, width: int = 640, height: int = 480, fps: int = 30):
        """
        Initialize camera

        Args:
            camera_id: Unique camera identifier
            width: Image width
            height: Image height
            fps: Frames per second
        """
        super().__init__(camera_id, "camera")
        self.width = width
        self.height = height
        self.fps = fps
        self.channels = 3  # RGB
        self._frame_count = 0

    def initialize(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """Initialize the camera"""
        success = super().initialize(config)

        if config:
            self.width = config.get('width', self.width)
            self.height = config.get('height', self.height)
            self.fps = config.get('fps', self.fps)

        logger.info(f"Camera {self.device_id} initialized: {self.width}x{self.height} @ {self.fps}fps")
        return success

    def read(self) -> CameraData:
        """
        Capture an image from the camera

        Returns:
            Camera data with captured image
        """
        # Simulated image capture (in real implementation, this would interface with actual camera)
        image = np.random.randint(0, 255, (self.height, self.width, self.channels), dtype=np.uint8)

        self._frame_count += 1
        self._reading_count += 1

        data = CameraData(
            timestamp=None,  # Will be set in __post_init__
            sensor_id=self.device_id,
            data=image,
            image=image,
            width=self.width,
            height=self.height,
            channels=self.channels,
            format="RGB"
        )

        self._last_reading = data
        return data

    def set_resolution(self, width: int, height: int) -> bool:
        """
        Set camera resolution

        Args:
            width: New width
            height: New height

        Returns:
            True if successful
        """
        self.width = width
        self.height = height
        logger.info(f"Camera {self.device_id} resolution set to {width}x{height}")
        return True

    def get_frame_count(self) -> int:
        """Get total number of frames captured"""
        return self._frame_count
