"""
Configuration management for ROS
"""
import yaml
import logging
from typing import Any, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class Config:
    """
    Configuration container
    """

    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """
        Initialize configuration

        Args:
            config_dict: Configuration dictionary
        """
        self._config = config_dict or {}

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value

        Args:
            key: Configuration key (supports dot notation, e.g., 'robot.speed')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value

        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def update(self, config_dict: Dict[str, Any]) -> None:
        """
        Update configuration with dictionary

        Args:
            config_dict: Configuration dictionary to merge
        """
        self._deep_update(self._config, config_dict)

    def _deep_update(self, base: dict, update: dict) -> None:
        """Recursively update nested dictionaries"""
        for key, value in update.items():
            if isinstance(value, dict) and key in base and isinstance(base[key], dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Get configuration as dictionary"""
        return self._config.copy()

    def __repr__(self) -> str:
        return f"Config({self._config})"


class ConfigManager:
    """
    Manages configuration loading and saving
    """

    @staticmethod
    def load_yaml(file_path: str) -> Config:
        """
        Load configuration from YAML file

        Args:
            file_path: Path to YAML file

        Returns:
            Configuration object
        """
        path = Path(file_path)

        if not path.exists():
            logger.warning(f"Config file not found: {file_path}")
            return Config()

        try:
            with open(path, 'r') as f:
                config_dict = yaml.safe_load(f)
                logger.info(f"Loaded configuration from {file_path}")
                return Config(config_dict or {})
        except Exception as e:
            logger.error(f"Error loading config file {file_path}: {e}")
            return Config()

    @staticmethod
    def save_yaml(config: Config, file_path: str) -> bool:
        """
        Save configuration to YAML file

        Args:
            config: Configuration object
            file_path: Path to save to

        Returns:
            True if successful
        """
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, 'w') as f:
                yaml.dump(config.to_dict(), f, default_flow_style=False)

            logger.info(f"Saved configuration to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving config file {file_path}: {e}")
            return False

    @staticmethod
    def load_json(file_path: str) -> Config:
        """
        Load configuration from JSON file

        Args:
            file_path: Path to JSON file

        Returns:
            Configuration object
        """
        import json

        path = Path(file_path)

        if not path.exists():
            logger.warning(f"Config file not found: {file_path}")
            return Config()

        try:
            with open(path, 'r') as f:
                config_dict = json.load(f)
                logger.info(f"Loaded configuration from {file_path}")
                return Config(config_dict)
        except Exception as e:
            logger.error(f"Error loading config file {file_path}: {e}")
            return Config()

    @staticmethod
    def save_json(config: Config, file_path: str) -> bool:
        """
        Save configuration to JSON file

        Args:
            config: Configuration object
            file_path: Path to save to

        Returns:
            True if successful
        """
        import json

        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, 'w') as f:
                json.dump(config.to_dict(), f, indent=2)

            logger.info(f"Saved configuration to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving config file {file_path}: {e}")
            return False
