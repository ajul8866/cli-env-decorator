"""Configuration management for the CLI environment decorator."""

import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

from .exceptions import ConfigError
from .io import read_file, write_file


class Config:
    """Manages configuration for the CLI environment decorator."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize configuration.
        
        Args:
            config_path: Path to the configuration file
        """
        self._config = {}
        self._config_path = Path(config_path) if config_path else self._get_default_path()
        self.load()

    def _get_default_path(self) -> Path:
        """Get the default configuration file path."""
        home_dir = Path.home()
        return home_dir / ".cli_env_decorator" / "config.json"

    def load(self):
        """Load configuration from file."""
        try:
            if self._config_path.exists():
                content = read_file(self._config_path)
                self._config = json.loads(content)
        except Exception as e:
            raise ConfigError(f"Failed to load config from {self._config_path}: {e}")

    def save(self):
        """Save current configuration to file."""
        try:
            # Ensure parent directory exists
            self._config_path.parent.mkdir(parents=True, exist_ok=True)
            content = json.dumps(self._config, indent=2)
            write_file(self._config_path, content)
        except Exception as e:
            raise ConfigError(f"Failed to save config to {self._config_path}: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key is not found
            
        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any):
        """Set a configuration value.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split(".")
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value

    def get_env_file(self) -> Path:
        """Get the environment file path from configuration."""
        env_file = self.get("env_file", ".env")
        if isinstance(env_file, str):
            env_file = Path(env_file)
        return env_file

    def get_display_keys(self) -> List[str]:
        """Get the list of keys to display."""
        return self.get("display_keys", [])

    def get_grouped_keys(self) -> Dict[str, str]:
        """Get the mapping of display names to grouped keys."""
        return self.get("grouped_keys", {})

    def get_format_config(self) -> Dict[str, Any]:
        """Get formatting configuration."""
        return self.get("format", {})

    def get_interpolation_vars(self) -> Dict[str, str]:
        """Get variables for string interpolation."""
        interpolation = self.get("interpolation", {})
        # Process any environment variables in interpolation values
        processed = {}
        for key, value in interpolation.items():
            if isinstance(value, str):
                # Safe interpolation - only allow direct env var access
                # This prevents executing arbitrary code
                if value.startswith("$") and value[1:] in os.environ:
                    processed[key] = os.environ[value[1:]]
                else:
                    processed[key] = value
            else:
                processed[key] = value
        return processed
