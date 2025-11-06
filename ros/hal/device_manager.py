"""
Device Manager - Manages all hardware devices
"""
import logging
from typing import Dict, List, Optional

from .device import Device, DeviceStatus

logger = logging.getLogger(__name__)


class DeviceManager:
    """
    Manages all hardware devices in the system
    """

    def __init__(self):
        """Initialize the device manager"""
        self._devices: Dict[str, Device] = {}
        logger.info("DeviceManager initialized")

    def register_device(self, device: Device) -> bool:
        """
        Register a device

        Args:
            device: Device to register

        Returns:
            True if registration successful
        """
        if device.device_id in self._devices:
            logger.warning(f"Device {device.device_id} already registered")
            return False

        self._devices[device.device_id] = device
        logger.info(f"Device {device.device_id} registered")
        return True

    def unregister_device(self, device_id: str) -> bool:
        """
        Unregister a device

        Args:
            device_id: ID of device to unregister

        Returns:
            True if unregistration successful
        """
        if device_id not in self._devices:
            logger.warning(f"Device {device_id} not found")
            return False

        device = self._devices[device_id]
        device.shutdown()
        del self._devices[device_id]
        logger.info(f"Device {device_id} unregistered")
        return True

    def get_device(self, device_id: str) -> Optional[Device]:
        """
        Get a device by ID

        Args:
            device_id: Device ID

        Returns:
            Device if found, None otherwise
        """
        return self._devices.get(device_id)

    def get_all_devices(self) -> List[Device]:
        """Get list of all registered devices"""
        return list(self._devices.values())

    def get_devices_by_type(self, device_type: str) -> List[Device]:
        """
        Get devices by type

        Args:
            device_type: Device type to filter by

        Returns:
            List of devices matching the type
        """
        return [d for d in self._devices.values() if d.device_type == device_type]

    def initialize_all(self) -> Dict[str, bool]:
        """
        Initialize all registered devices

        Returns:
            Dictionary mapping device IDs to initialization success
        """
        results = {}
        for device_id, device in self._devices.items():
            try:
                results[device_id] = device.initialize()
            except Exception as e:
                logger.error(f"Error initializing device {device_id}: {e}")
                results[device_id] = False
        return results

    def shutdown_all(self) -> None:
        """Shutdown all registered devices"""
        for device in self._devices.values():
            try:
                device.shutdown()
            except Exception as e:
                logger.error(f"Error shutting down device {device.device_id}: {e}")

    def get_device_status(self) -> Dict[str, DeviceStatus]:
        """Get status of all devices"""
        return {device_id: device.get_status()
                for device_id, device in self._devices.items()}

    def health_check(self) -> Dict[str, bool]:
        """
        Perform health check on all devices

        Returns:
            Dictionary mapping device IDs to health status
        """
        health = {}
        for device_id, device in self._devices.items():
            status = device.get_status()
            health[device_id] = status in [DeviceStatus.READY, DeviceStatus.RUNNING]
        return health
