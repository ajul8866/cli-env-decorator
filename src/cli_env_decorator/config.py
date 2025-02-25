"""Configuration management for the CLI environment decorator.

This module handles loading and managing configuration for environment
decoration, including variable selection, formatting rules, and display options.
"""

import os
import json
import yaml
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from .exceptions import ConfigError
from .defaults import DEFAULT_CONFIG


class Config:
    """Configuration manager for environment decoration settings.
    
    Handles loading configuration from files and environment variables,
    merging multiple sources, and validating the final configuration.
    """
    
    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize configuration with optional config file path.
        
        Args:
            config_path: Path to configuration file (JSON or YAML)
        """
        self.config_path = Path(config_path) if config_path else None
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load and merge configuration from all sources.
        
        Returns:
            Merged configuration dictionary
        """
        config = DEFAULT_CONFIG.copy()
        
        # Load from config file if specified
        if self.config_path and self.config_path.exists():
            try:
                file_config = self._load_config_file(self.config_path)
                config.update(file_config)
            except Exception as e:
                raise ConfigError(f"Failed to load config from {self.config_path}: {str(e)}") from e
        
        # Override with environment variables
        env_config = self._load_env_config()
        self._deep_update(config, env_config)
        
        return config
    
    def _load_config_file(self, path: Path) -> Dict[str, Any]:
        """Load configuration from a file (JSON or YAML).
        
        Args:
            path: Path to configuration file
            
        Returns:
            Configuration dictionary from file
        """
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() in ['.yaml', '.yml']:
                try:
                    import yaml
                    return yaml.safe_load(f) or {}
                except ImportError:
                    raise ConfigError("PyYAML is required to load YAML config files")
            elif path.suffix.lower() == '.json':
                return json.load(f)
            else:
                raise ConfigError(f"Unsupported config file format: {path.suffix}")
    
    def _load_env_config(self) -> Dict[str, Any]:
        """Load configuration from environment variables.
        
        Returns:
            Configuration dictionary from environment variables
        """
        env_config = {}
        
        # Map environment variables to config keys
        env_mappings = {
            'CLI_ENV_DECORATOR_DISPLAY_KEYS': 'display.keys',
            'CLI_ENV_DECORATOR_HIDE_KEYS': 'display.hide_keys',
            'CLI_ENV_DECORATOR_SHOW_ALL': 'display.show_all',
            'CLI_ENV_DECORATOR_FORMAT': 'display.format',
            'CLI_ENV_DECORATOR_POSITION': 'display.position',
            'CLI_ENV_DECORATOR_COLOR': 'display.color',
            'CLI_ENV_DECORATOR_AUTO_REFRESH': 'auto_refresh.enabled',
            'CLI_ENV_DECORATOR_REFRESH_INTERVAL': 'auto_refresh.interval',
        }
        
        for env_var, config_key in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(env_config, config_key, self._parse_env_value(value))
        
        return env_config
    
    def _parse_env_value(self, value: str) -> Any:
        """Parse environment variable value to appropriate type.
        
        Args:
            value: Raw environment variable value
            
        Returns:
            Parsed value (bool, int, list, or string)
        """
        # Boolean values
        if value.lower() in ['true', 'false']:
            return value.lower() == 'true'
        
        # Integer values
        try:
            return int(value)
        except ValueError:
            pass
        
        # Comma-separated lists
        if ',' in value:
            return [item.strip() for item in value.split(',') if item.strip()]
        
        # Default to string
        return value
    
    def _set_nested_value(self, config: Dict, key_path: str, value: Any):
        """Set a nested value in the config dictionary.
        
        Args:
            config: Configuration dictionary
            key_path: Dot-separated path to the key
            value: Value to set
        """
        keys = key_path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
    
    def _deep_update(self, base: Dict, update: Dict):
        """Deep update base dictionary with update dictionary.
        
        Args:
            base: Base dictionary to update
            update: Dictionary with updates
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_update(base[key], value)
            else:
                base[key] = value
    
    def get_display_keys(self) -> List[str]:
        """Get the list of keys to display.
        
        Returns:
            List of environment variable keys to display
        """
        if self._config.get('display', {}).get('show_all', False):
            return []  # Empty list means show all
        
        keys = self._config.get('display', {}).get('keys', [])
        if isinstance(keys, str):
            return [keys]
        return keys
    
    def get_hide_keys(self) -> List[str]:
        """Get the list of keys to hide.
        
        Returns:
            List of environment variable keys to hide
        """
        keys = self._config.get('display', {}).get('hide_keys', [])
        if isinstance(keys, str):
            return [keys]
        return keys
    
    def get_display_format(self) -> str:
        """Get the display format string.
        
        Returns:
            Format string for displaying variables
        """
        return self._config.get('display', {}).get('format', '{key}: {value}')
    
    def get_position(self) -> str:
        """Get the display position.
        
        Returns:
            Position string ('top', 'bottom', 'left', 'right')
        """
        return self._config.get('display', {}).get('position', 'bottom')
    
    def get_color(self) -> bool:
        """Get whether to use colors.
        
        Returns:
            True if colors should be used
        """
        return self._config.get('display', {}).get('color', True)
    
    def get_auto_refresh(self) -> Dict[str, Any]:
        """Get auto-refresh configuration.
        
        Returns:
            Auto-refresh configuration dictionary
        """
        return self._config.get('auto_refresh', {'enabled': False, 'interval': 5})
    
    def get_variable_config(self, key: str) -> Dict[str, Any]:
        """Get configuration for a specific variable.
        
        Args:
            key: Variable key
            
        Returns:
            Configuration dictionary for the variable
        """
        var_configs = self._config.get('variables', {})
        return var_configs.get(key, {})
    
    def get_group_config(self, group: str) -> Dict[str, Any]:
        """Get configuration for a variable group.
        
        Args:
            group: Group name
            
        Returns:
            Configuration dictionary for the group
        """
        group_configs = self._config.get('groups', {})
        return group_configs.get(group, {})
    
    def get_formatter_config(self) -> Dict[str, Any]:
        """Get formatter configuration.
        
        Returns:
            Formatter configuration dictionary
        """
        return self._config.get('formatter', {})
    
    def reload(self):
        """Reload the configuration from sources."""
        self._config = self._load_config()
    
    def to_dict(self) -> Dict[str, Any]:
        """Get the full configuration as a dictionary.
        
        Returns:
            Complete configuration dictionary
        """
        return self._config.copy()
    
    def __getitem__(self, key: str) -> Any:
        """Get configuration value using dictionary syntax.
        
        Args:
            key: Configuration key
            
        Returns:
            Configuration value
        """
        return self._config.get(key)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value with default.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        return self._config.get(key, default)


def load_config(config_path: Optional[Union[str, Path]] = None) -> Config:
    """Load configuration from the specified path or default locations.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        Loaded configuration
    """
    if config_path is None:
        # Check common config locations
        for path in ['.env-decorator.json', '.env-decorator.yaml', 'env-decorator.config.json']:
            if os.path.exists(path):
                config_path = path
                break
    
    return Config(config_path)
