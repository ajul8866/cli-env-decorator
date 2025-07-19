"""Configuration management for cli-env-decorator."""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .exceptions import ConfigError
from .models import FilterConfig, StyleConfig, DecoratorConfig


def _find_config_file() -> Optional[Path]:
    """Find the configuration file in the current directory or home directory."""
    config_name = ".env-decorator.yml"
    cwd_config = Path.cwd() / config_name
    home_config = Path.home() / config_name

    if cwd_config.exists():
        return cwd_config
    elif home_config.exists():
        return home_config
    return None


def _load_yaml_config(path: Path) -> Dict[str, Any]:
    """Load configuration from a YAML file."""
    try:
        with open(path, "r") as f:
            config = yaml.safe_load(f) or {}
        return config
    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in {path}: {e}")
    except Exception as e:
        raise ConfigError(f"Could not read config file {path}: {e}")


def _merge_with_defaults(config: Dict[str, Any]) -> Dict[str, Any]:
    """Merge loaded config with default values."""
    from . import defaults
    
    merged = {"style": {}, "filter": {}}
    
    # Merge style config
    if "style" in config:
        merged["style"].update(defaults.STYLE_CONFIG)
        merged["style"].update(config["style"])
    else:
        merged["style"] = defaults.STYLE_CONFIG.copy()
    
    # Merge filter config
    if "filter" in config:
        if "include_patterns" in config["filter"]:
            merged["filter"]["include_patterns"] = config["filter"]["include_patterns"]
        else:
            merged["filter"]["include_patterns"] = defaults.DEFAULT_INCLUDE_PATTERNS
            
        if "exclude_patterns" in config["filter"]:
            merged["filter"]["exclude_patterns"] = config["filter"]["exclude_patterns"]
        else:
            merged["filter"]["exclude_patterns"] = defaults.DEFAULT_EXCLUDE_PATTERNS
            
        if "max_items" in config["filter"]:
            merged["filter"]["max_items"] = config["filter"]["max_items"]
        else:
            merged["filter"]["max_items"] = defaults.DEFAULT_MAX_ITEMS
    else:
        merged["filter"] = {
            "include_patterns": defaults.DEFAULT_INCLUDE_PATTERNS,
            "exclude_patterns": defaults.DEFAULT_EXCLUDE_PATTERNS,
            "max_items": defaults.DEFAULT_MAX_ITEMS,
        }
    
    # Add env_file path if present
    if "env_file" in config:
        merged["env_file"] = config["env_file"]
    else:
        merged["env_file"] = None
        
    return merged


def _create_config_model(config_dict: Dict[str, Any]) -> DecoratorConfig:
    """Create a DecoratorConfig from a dictionary."""
    style_config = StyleConfig(**config_dict["style"])
    filter_config = FilterConfig(**config_dict["filter"])
    
    return DecoratorConfig(
        env_file=config_dict.get("env_file"),
        style=style_config,
        filter=filter_config,
    )


def load_config(path: Optional[str] = None) -> DecoratorConfig:
    """Load and return configuration.
    
    Args:
        path: Optional path to the config file. If not provided,
              will search for .env-decorator.yml in current or home directory.
              
    Returns:
        DecoratorConfig: The loaded configuration
        
    Raises:
        ConfigError: If config file cannot be loaded or parsed
    """
    config_path = None
    
    if path:
        config_path = Path(path)
        if not config_path.exists():
            raise ConfigError(f"Config file not found: {config_path}")
    else:
        config_path = _find_config_file()
    
    if config_path:
        config_dict = _load_yaml_config(config_path)
    else:
        config_dict = {}
    
    # Get env_file from environment if not in config
    if "env_file" not in config_dict and "CLI_DECORATOR_ENV_FILE" in os.environ:
        config_dict["env_file"] = os.environ["CLI_DECORATOR_ENV_FILE"]
    
    merged_config = _merge_with_defaults(config_dict)
    return _create_config_model(merged_config)


def get_default_config() -> DecoratorConfig:
    """Get the default configuration without loading any files."""
    from . import defaults
    
    style_config = StyleConfig(**defaults.STYLE_CONFIG)
    filter_config = FilterConfig(
        include_patterns=defaults.DEFAULT_INCLUDE_PATTERNS,
        exclude_patterns=defaults.DEFAULT_EXCLUDE_PATTERNS,
        max_items=defaults.DEFAULT_MAX_ITEMS,
    )
    
    return DecoratorConfig(
        env_file=None,
        style=style_config,
        filter=filter_config,
    )
