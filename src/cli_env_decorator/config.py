"""Configuration management for CLI Environment Decorator."""

import os
import json
import yaml
from typing import Dict, Any, Optional, List
from pathlib import Path
from .exceptions import ConfigError, ConfigFileNotFoundError
from .environment import EnvironmentManager
from .defaults import DEFAULT_CONFIG, BANNER_DEFAULTS


class Config:
    """Configuration management class.
    
    Handles loading and accessing configuration from files,
    environment variables, and defaults.
    """

    def __init__(self, config_path: Optional[str] = None, env_manager: Optional[EnvironmentManager] = None):
        """Initialize configuration.
        
        Args:
            config_path: Path to configuration file (optional)
            env_manager: Environment manager instance (optional)
        """
        self.env_manager = env_manager or EnvironmentManager()
        self._config = DEFAULT_CONFIG.copy()
        self._banner_config = BANNER_DEFAULTS.copy()
        
        if config_path:
            self._load_from_file(config_path)
        
        self._load_from_environment()
        self._validate_config()

    def _load_from_file(self, config_path: str) -> None:
        """Load configuration from a file.
        
        Args:
            config_path: Path to configuration file
            
        Raises:
            ConfigFileNotFoundError: If config file doesn't exist
            ConfigError: If config file is invalid
        """
        path = Path(config_path)
        if not path.exists():
            raise ConfigFileNotFoundError(f"Configuration file not found: {config_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                if path.suffix.lower() in ['.yml', '.yaml']:
                    file_config = yaml.safe_load(f) or {}
                elif path.suffix.lower() == '.json':
                    file_config = json.load(f)
                else:
                    raise ConfigError(f"Unsupported config file format: {path.suffix}")
            
            self._config.update(file_config.get('decorator', {}))
            
            # Load banner configuration if present
            if 'banner' in file_config:
                self._banner_config.update(file_config['banner'])
                
        except (yaml.YAMLError, json.JSONDecodeError) as e:
            raise ConfigError(f"Invalid configuration file format: {e}")
        except Exception as e:
            raise ConfigError(f"Error loading configuration file: {e}")

    def _load_from_environment(self) -> None:
        """Load configuration from environment variables."""
        env_prefix = 'CLI_ENV_DECORATOR_'
        banner_prefix = 'CLI_ENV_BANNER_'
        
        # Load main configuration from environment
        for key, value in os.environ.items():
            if key.startswith(env_prefix):
                config_key = key[len(env_prefix):].lower()
                # Convert environment variable string to appropriate type
                if value.lower() in ('true', 'false'):
                    self._config[config_key] = value.lower() == 'true'
                elif value.isdigit():
                    self._config[config_key] = int(value)
                else:
                    self._config[config_key] = value
        
        # Load banner configuration from environment
        for key, value in os.environ.items():
            if key.startswith(banner_prefix):
                config_key = key[len(banner_prefix):].lower()
                if config_key == 'enabled':
                    self._banner_config['enabled'] = value.lower() == 'true'
                elif config_key == 'width':
                    self._banner_config['width'] = int(value)
                elif config_key == 'use_variables':
                    self._banner_config['use_variables'] = value.lower() == 'true'
                elif config_key == 'text':
                    self._banner_config['text'] = value
                elif config_key == 'style':
                    self._banner_config['style'] = value
                elif config_key == 'color':
                    self._banner_config['color'] = value

    def _validate_config(self) -> None:
        """Validate the loaded configuration.
        
        Raises:
            ConfigError: If configuration is invalid
        """
        # Validate required fields
        if not self._config.get('source_file'):
            raise ConfigError("Source file must be specified")
        
        # Validate source file exists
        if not os.path.exists(self._config['source_file']):
            raise ConfigError(f"Source file not found: {self._config['source_file']}")
        
        # Validate display configuration
        if not isinstance(self._config.get('display_keys'), list):
            raise ConfigError("Display keys must be a list")
        
        # Validate banner configuration
        if self._banner_config.get('width', 0) <= 0:
            self._banner_config['width'] = 80
        
        if self._banner_config.get('style') not in ['standard', 'block', 'simple']:
            self._banner_config['style'] = 'standard'

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        return self._config.get(key, default)

    def get_terminal_width(self) -> int:
        """Get terminal width for display.
        
        Returns:
            Terminal width in characters
        """
        return self._config.get('terminal_width', 80)

    def is_enabled(self) -> bool:
        """Check if decoration is enabled.
        
        Returns:
            True if decoration is enabled
        """
        return self._config.get('enabled', True)

    def get_source_file(self) -> str:
        """Get source file path.
        
        Returns:
            Path to source file
        """
        return self._config.get('source_file', '')

    def get_display_keys(self) -> List[str]:
        """Get list of keys to display.
        
        Returns:
            List of key names
        """
        return self._config.get('display_keys', [])

    def get_group_separator(self) -> str:
        """Get group separator for .NET style variables.
        
        Returns:
            Separator string
        """
        return self._config.get('group_separator', ':')

    def get_key_format(self) -> str:
        """Get format for displaying keys.
        
        Returns:
            Format string
        """
        return self._config.get('key_format', '{key}:')

    def get_value_format(self) -> str:
        """Get format for displaying values.
        
        Returns:
            Format string
        """
        return self._config.get('value_format', ' {value}')

    def get_separator(self) -> str:
        """Get separator between key-value pairs.
        
        Returns:
            Separator string
        """
        return self._config.get('separator', ' | ')

    def get_color_scheme(self) -> Dict[str, str]:
        """Get color scheme configuration.
        
        Returns:
            Dictionary of color mappings
        """
        return self._config.get('color_scheme', {})

    def is_banner_enabled(self) -> bool:
        """Check if banner display is enabled.
        
        Returns:
            True if banner is enabled
        """
        return self._banner_config.get('enabled', False)

    def get_banner_width(self) -> int:
        """Get banner width.
        
        Returns:
            Banner width in characters
        """
        return self._banner_config.get('width', 80)

    def get_banner_text(self) -> Optional[str]:
        """Get banner text.
        
        Returns:
            Banner text or None if not configured
        """
        return self._banner_config.get('text')

    def get_banner_style(self) -> str:
        """Get banner style.
        
        Returns:
            Banner style ('standard', 'block', or 'simple')
        """
        return self._banner_config.get('style', 'standard')

    def get_banner_color(self) -> Optional[str]:
        """Get banner color.
        
        Returns:
            Color name or None if no color
        """
        return self._banner_config.get('color')

    def get_banner_use_variables(self) -> bool:
        """Check if banner text should use variable substitution.
        
        Returns:
            True if variables should be substituted
        """
        return self._banner_config.get('use_variables', False)

    def get_banner_messages(self) -> Optional[List[str]]:
        """Get list of random banner messages.
        
        Returns:
            List of messages or None if not configured
        """
        return self._banner_config.get('messages')
