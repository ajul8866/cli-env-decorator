"""Configuration management for cli-env-decorator."""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from . import defaults
from .exceptions import ConfigError


class Config:
    """Configuration for the CLI environment decorator."""

    def __init__(
        self,
        env_file: Optional[Union[str, Path]] = None,
        config_file: Optional[Union[str, Path]] = None,
        variables: Optional[List[str]] = None,
        format_string: Optional[str] = None,
        position: Optional[str] = None,
        grouping_enabled: Optional[bool] = None,
        hide_on_empty: Optional[bool] = None,
        padding: Optional[int] = None,
        delimiter: Optional[str] = None,
        alignment: Optional[str] = None,
    ):
        """Initialize configuration.

        Args:
            env_file: Path to the environment file (.env)
            config_file: Path to the configuration file
            variables: List of variables to display
            format_string: Format string for display
            position: Position of the display (header/footer)
            grouping_enabled: Enable .NET-style grouping
            hide_on_empty: Hide display if no variables are found
            padding: Padding around the display
            delimiter: Delimiter between variables
            alignment: Text alignment (left/center/right)
        """
        self.env_file = Path(env_file) if env_file else None
        self.config_file = Path(config_file) if config_file else None
        self.variables = variables or defaults.DEFAULT_VARIABLES
        self.format_string = format_string or defaults.DEFAULT_FORMAT_STRING
        self.position = position or defaults.DEFAULT_POSITION
        self.grouping_enabled = grouping_enabled if grouping_enabled is not None else defaults.DEFAULT_GROUPING_ENABLED
        self.hide_on_empty = hide_on_empty if hide_on_empty is not None else defaults.DEFAULT_HIDE_ON_EMPTY
        self.padding = padding if padding is not None else defaults.DEFAULT_PADDING
        self.delimiter = delimiter or defaults.DEFAULT_DELIMITER
        self.alignment = alignment or defaults.DEFAULT_ALIGNMENT

        # Validate configuration
        self._validate()

    @classmethod
    def from_file(cls, config_path: Union[str, Path]) -> "Config":
        """Load configuration from a file.

        Args:
            config_path: Path to the configuration file

        Returns:
            Config instance with loaded values

        Raises:
            ConfigError: If configuration file cannot be loaded or parsed
        """
        path = Path(config_path)
        if not path.exists():
            # Return default configuration if file doesn't exist
            return cls()

        try:
            if path.suffix == '.json':
                import json
                with open(path, 'r') as f:
                    data = json.load(f)
            elif path.suffix in ['.yaml', '.yml']:
                try:
                    import yaml
                    with open(path, 'r') as f:
                        data = yaml.safe_load(f)
                except ImportError:
                    raise ConfigError("PyYAML is required to load YAML config files")
            else:
                raise ConfigError(f"Unsupported config file format: {path.suffix}")
        except Exception as e:
            raise ConfigError(f"Failed to load config from {path}: {e}")

        return cls(**data)

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables.

        Returns:
            Config instance with values from environment
        """
        kwargs = {}
        
        if 'ENV_DECORATOR_ENV_FILE' in os.environ:
            kwargs['env_file'] = os.environ['ENV_DECORATOR_ENV_FILE']
        if 'ENV_DECORATOR_CONFIG_FILE' in os.environ:
            kwargs['config_file'] = os.environ['ENV_DECORATOR_CONFIG_FILE']
        if 'ENV_DECORATOR_VARIABLES' in os.environ:
            kwargs['variables'] = os.environ['ENV_DECORATOR_VARIABLES'].split(',')
        if 'ENV_DECORATOR_FORMAT_STRING' in os.environ:
            kwargs['format_string'] = os.environ['ENV_DECORATOR_FORMAT_STRING']
        if 'ENV_DECORATOR_POSITION' in os.environ:
            kwargs['position'] = os.environ['ENV_DECORATOR_POSITION']
        if 'ENV_DECORATOR_GROUPING_ENABLED' in os.environ:
            kwargs['grouping_enabled'] = os.environ['ENV_DECORATOR_GROUPING_ENABLED'].lower() == 'true'
        if 'ENV_DECORATOR_HIDE_ON_EMPTY' in os.environ:
            kwargs['hide_on_empty'] = os.environ['ENV_DECORATOR_HIDE_ON_EMPTY'].lower() == 'true'
        if 'ENV_DECORATOR_PADDING' in os.environ:
            try:
                kwargs['padding'] = int(os.environ['ENV_DECORATOR_PADDING'])
            except ValueError:
                pass  # Use default if invalid
        if 'ENV_DECORATOR_DELIMITER' in os.environ:
            kwargs['delimiter'] = os.environ['ENV_DECORATOR_DELIMITER']
        if 'ENV_DECORATOR_ALIGNMENT' in os.environ:
            kwargs['alignment'] = os.environ['ENV_DECORATOR_ALIGNMENT']

        return cls(**kwargs)

    def _validate(self) -> None:
        """Validate the configuration values.

        Raises:
            ConfigError: If configuration is invalid
        """
        if self.position not in ['header', 'footer']:
            raise ConfigError(f"Invalid position: {self.position}. Must be 'header' or 'footer'")

        if self.alignment not in ['left', 'center', 'right']:
            raise ConfigError(f"Invalid alignment: {self.alignment}. Must be 'left', 'center', or 'right'")

        if self.padding < 0:
            raise ConfigError("Padding must be non-negative")

        if self.env_file and not self.env_file.exists():
            raise ConfigError(f"Environment file not found: {self.env_file}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to a dictionary.

        Returns:
            Dictionary representation of the configuration
        """
        return {
            'env_file': str(self.env_file) if self.env_file else None,
            'config_file': str(self.config_file) if self.config_file else None,
            'variables': self.variables,
            'format_string': self.format_string,
            'position': self.position,
            'grouping_enabled': self.grouping_enabled,
            'hide_on_empty': self.hide_on_empty,
            'padding': self.padding,
            'delimiter': self.delimiter,
            'alignment': self.alignment,
        }

    def save(self, path: Optional[Union[str, Path]] = None) -> None:
        """Save configuration to a file.

        Args:
            path: Path to save the configuration to. If None, uses self.config_file

        Raises:
            ConfigError: If configuration cannot be saved
        """
        target_path = Path(path) if path else self.config_file
        if not target_path:
            raise ConfigError("No path specified for saving configuration")

        target_path.parent.mkdir(parents=True, exist_ok=True)
        data = self.to_dict()

        try:
            if target_path.suffix == '.json':
                import json
                with open(target_path, 'w') as f:
                    json.dump(data, f, indent=2)
            elif target_path.suffix in ['.yaml', '.yml']:
                try:
                    import yaml
                    with open(target_path, 'w') as f:
                        yaml.dump(data, f, default_flow_style=False, sort_keys=False)
                except ImportError:
                    raise ConfigError("PyYAML is required to save YAML config files")
            else:
                raise ConfigError(f"Unsupported config file format: {target_path.suffix}")
        except Exception as e:
            raise ConfigError(f"Failed to save config to {target_path}: {e}")


def load_config(
    config_file: Optional[Union[str, Path]] = None,
    env_file: Optional[Union[str, Path]] = None,
    variables: Optional[List[str]] = None,
    **kwargs
) -> Config:
    """Load configuration from various sources.

    Priority order:
    1. Direct arguments
    2. Configuration file
    3. Environment variables
    4. Default values

    Args:
        config_file: Path to configuration file
        env_file: Path to environment file
        variables: List of variables to display
        **kwargs: Additional configuration arguments

    Returns:
        Loaded configuration
    """
    # Start with default config
    config = Config(env_file=env_file, variables=variables, **kwargs)

    # Override with environment variables
    env_config = Config.from_env()
    env_dict = env_config.to_dict()
    # Remove None values
    env_dict = {k: v for k, v in env_dict.items() if v is not None}
    
    # Override with config file if specified
    if config_file:
        file_config = Config.from_file(config_file)
        config_dict = file_config.to_dict()
        # Remove None values
        config_dict = {k: v for k, v in config_dict.items() if v is not None}
        # Merge: file overrides env
        merged_dict = {**env_dict, **config_dict}
    else:
        merged_dict = env_dict

    # Override with direct arguments
    direct_dict = {
        'env_file': env_file,
        'variables': variables,
        **{k: v for k, v in kwargs.items() if v is not None}
    }
    # Merge: direct arguments have highest priority
    final_dict = {**merged_dict, **direct_dict}

    return Config(**final_dict)
