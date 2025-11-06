"""
Logging utilities for ROS
"""
import logging
import sys
from typing import Optional
from pathlib import Path


def setup_logging(level: int = logging.INFO,
                 log_file: Optional[str] = None,
                 format_string: Optional[str] = None) -> None:
    """
    Setup logging configuration

    Args:
        level: Logging level
        log_file: Optional file to log to
        format_string: Optional custom format string
    """
    if format_string is None:
        format_string = '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s'

    # Create formatter
    formatter = logging.Formatter(format_string)

    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # File handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    logging.info(f"Logging initialized at level {logging.getLevelName(level)}")


def get_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    """
    Get a logger with the specified name

    Args:
        name: Logger name
        level: Optional logging level

    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)

    if level is not None:
        logger.setLevel(level)

    return logger


class DiagnosticsLogger:
    """
    Specialized logger for robot diagnostics
    """

    def __init__(self, name: str = "diagnostics"):
        """
        Initialize diagnostics logger

        Args:
            name: Logger name
        """
        self.logger = get_logger(name)
        self._counters = {}
        self._timers = {}

    def log_sensor_reading(self, sensor_id: str, value: any) -> None:
        """
        Log sensor reading

        Args:
            sensor_id: Sensor identifier
            value: Sensor value
        """
        self.logger.debug(f"Sensor [{sensor_id}]: {value}")

    def log_actuator_command(self, actuator_id: str, command: any) -> None:
        """
        Log actuator command

        Args:
            actuator_id: Actuator identifier
            command: Command sent
        """
        self.logger.debug(f"Actuator [{actuator_id}]: {command}")

    def log_performance(self, metric_name: str, value: float) -> None:
        """
        Log performance metric

        Args:
            metric_name: Name of metric
            value: Metric value
        """
        self.logger.info(f"Performance [{metric_name}]: {value:.4f}")

    def increment_counter(self, counter_name: str, amount: int = 1) -> None:
        """
        Increment a counter

        Args:
            counter_name: Counter name
            amount: Amount to increment
        """
        if counter_name not in self._counters:
            self._counters[counter_name] = 0
        self._counters[counter_name] += amount

    def get_counter(self, counter_name: str) -> int:
        """
        Get counter value

        Args:
            counter_name: Counter name

        Returns:
            Counter value
        """
        return self._counters.get(counter_name, 0)

    def reset_counter(self, counter_name: str) -> None:
        """
        Reset a counter

        Args:
            counter_name: Counter name
        """
        self._counters[counter_name] = 0

    def log_warning(self, message: str) -> None:
        """Log a warning"""
        self.logger.warning(message)

    def log_error(self, message: str) -> None:
        """Log an error"""
        self.logger.error(message)

    def log_info(self, message: str) -> None:
        """Log an info message"""
        self.logger.info(message)
