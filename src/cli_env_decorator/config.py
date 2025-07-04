"""Configuration management for cli_env_decorator."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .exceptions import ConfigurationError
from .models import DisplayConfig, EnvironmentConfig, Settings, DisplaySettings
from .defaults import DEFAULT_CONFIG


class ConfigManager:
    """Manages configuration for the CLI environment decorator."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize the configuration manager.

        Args:
            config_path: Path to the configuration file. If None, uses default paths.
        """
        self._settings: Optional[Settings] = None
        self._config_path: Optional[Path] = None

        # Set configuration file path
        if config_path:
            self._config_path = Path(config_path)
        else:
            self._config_path = self._find_config_file()

    def _find_config_file(self) -> Optional[Path]:
        """Find the configuration file in standard locations.

        Returns:
            Path to the configuration file, or None if not found.
        """
        # Check current directory
        config_file = Path.cwd() / ".env-decorator.yaml"
        if config_file.exists():
            return config_file

        config_file = Path.cwd() / ".env-decorator.yml"
        if config_file.exists():
            return config_file

        config_file = Path.cwd() / ".env-decorator.json"
        if config_file.exists():
            return config_file

        # Check user home directory
        home_config = Path.home() / ".env-decorator.yaml"
        if home_config.exists():
            return home_config

        home_config = Path.home() / ".env-decorator.yml"
        if home_config.exists():
            return home_config

        home_config = Path.home() / ".env-decorator.json"
        if home_config.exists():
            return home_config

        return None

    def load(self) -> Settings:
        """Load configuration from file or environment variables.

        Returns:
            The loaded settings.

        Raises:
            ConfigurationError: If configuration cannot be loaded.
        """
        config_data: Dict[str, Any] = {}

        # Load from file if it exists
        if self._config_path and self._config_path.exists():
            try:
                config_data = self._load_from_file()
            except Exception as e:
                raise ConfigurationError(f"Failed to load config from {self._config_path}: {e}")

        # Override with environment variables
        env_config = self._load_from_env()
        self._merge_config(config_data, env_config)

        # Apply defaults
        self._merge_config(config_data, DEFAULT_CONFIG)

        try:
            self._settings = Settings(**config_data)
            return self._settings
        except Exception as e:
            raise ConfigurationError(f"Invalid configuration: {e}")

    def get_settings(self) -> Settings:
        """Get the current settings, loading them if necessary.

        Returns:
            The current settings.

        Raises:
            ConfigurationError: If configuration cannot be loaded.
        """
        if self._settings is None:
            self._settings = self.load()
        return self._settings

    def _load_from_file(self) -> Dict[str, Any]:
        """Load configuration from a file.

        Returns:
            Configuration data as a dictionary.

        Raises:
            ConfigurationError: If the file cannot be loaded.
        """
        if not self._config_path or not self._config_path.exists():
            return {}

        try:
            import yaml
            with open(self._config_path, "r") as f:
                return yaml.safe_load(f) or {}
        except ImportError:
            # Try with json if yaml is not available
            try:
                import json
                with open(self._config_path, "r") as f:
                    return json.load(f) or {}
            except Exception as e:
                raise ConfigurationError(f"Failed to load config file: {e}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load config file: {e}")

    def _load_from_env(self) -> Dict[str, Any]:
        """Load configuration from environment variables.

        Returns:
            Configuration data as a dictionary.
        """
        env_config = {}

        # Environment file configuration
        env_file = os.getenv("ENV_DECORATOR_FILE")
        if env_file:
            env_config["environment"] = env_config.get("environment", {})
            env_config["environment"]["file_path"] = env_file

        # Prefix for environment variables
        env_prefix = os.getenv("ENV_DECORATOR_PREFIX")
        if env_prefix:
            env_config["environment"] = env_config.get("environment", {})
            env_config["environment"]["prefix"] = env_prefix

        # Display configuration
        enabled_keys = os.getenv("ENV_DECORATOR_KEYS")
        if enabled_keys:
            env_config["display"] = env_config.get("display", {})
            env_config["display"]["enabled_keys"] = [k.strip() for k in enabled_keys.split(",")]

        # Position
        position = os.getenv("ENV_DECORATOR_POSITION")
        if position:
            env_config["display_settings"] = env_config.get("display_settings", {})
            env_config["display_settings"]["position"] = position.lower()

        # Show title
        show_title = os.getenv("ENV_DECORATOR_SHOW_TITLE")
        if show_title is not None:
            env_config["display_settings"] = env_config.get("display_settings", {})
            env_config["display_settings"]["show_title"] = show_title.lower() in ("true", "1", "yes")

        # Show border
        show_border = os.getenv("ENV_DECORATOR_SHOW_BORDER")
        if show_border is not None:
            env_config["display_settings"] = env_config.get("display_settings", {})
            env_config["display_settings"]["show_border"] = show_border.lower() in ("true", "1", "yes")

        # Max width
        max_width = os.getenv("ENV_DECORATOR_MAX_WIDTH")
        if max_width:
            env_config["display_settings"] = env_config.get("display_settings", {})
            try:
                env_config["display_settings"]["max_width"] = int(max_width)
            except ValueError:
                pass  # Keep default if invalid

        # Quiet mode
        quiet = os.getenv("ENV_DECORATOR_QUIET")
        if quiet is not None:
            env_config["quiet"] = quiet.lower() in ("true", "1", "yes")

        # Verbose mode
        verbose = os.getenv("ENV_DECORATOR_VERBOSE")
        if verbose is not None:
            env_config["verbose"] = verbose.lower() in ("true", "1", "yes")

        # Watch file
        watch_file = os.getenv("ENV_DECORATOR_WATCH")
        if watch_file is not None:
            env_config["watch_file"] = watch_file.lower() in ("true", "1", "yes")

        # Cache enabled
        cache_enabled = os.getenv("ENV_DECORATOR_CACHE")
        if cache_enabled is not None:
            env_config["cache_enabled"] = cache_enabled.lower() in ("true", "1", "yes")

        # Interactive mode
        interactive = os.getenv("ENV_DECORATOR_INTERACTIVE")
        if interactive is not None:
            env_config["interactive"] = interactive.lower() in ("true", "1", "yes")

        return env_config

    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """Merge configuration dictionaries.

        Args:
            base: The base configuration dictionary to merge into.
            override: The override configuration dictionary.
        """
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
