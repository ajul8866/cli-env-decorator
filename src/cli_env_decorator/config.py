"""Configuration management for the CLI environment decorator."""

import os
from pathlib import Path
from typing import Dict, List, Optional

from .exceptions import ConfigFileError
from .io import get_project_root, load_json_file
from .loader import load_config_file
from .models import Config


def find_config_file(start_path: Optional[Path] = None) -> Optional[Path]:
    """Find the configuration file in the directory hierarchy.
    
    Args:
        start_path: Starting directory for the search. Defaults to current directory.
        
    Returns:
        Path to the config file if found, None otherwise.
    """
    if start_path is None:
        start_path = Path.cwd()
        
    # Try to find config file in current directory and up the hierarchy
    current = start_path.resolve()
    project_root = get_project_root()
    
    while True:
        config_path = current / "cli_env_decorator.json"
        if config_path.exists():
            return config_path
            
        if current == project_root or current.parent == current:
            break
        current = current.parent
        
    return None


def load_config(config_file: Optional[Union[str, Path]] = None) -> Config:
    """Load configuration from file or create default config.
    
    Args:
        config_file: Optional path to the config file.
        
    Returns:
        Config object with loaded settings.
    """
    # Try to find config file if not specified
    if config_file is None:
        config_file = find_config_file()
        
    # Load config if file exists
    if config_file and Path(config_file).exists():
        try:
            config_data = load_json_file(config_file)
            return Config(**config_data)
        except Exception as e:
            raise ConfigFileError(f"Failed to load config from {config_file}: {e}")
            
    # Return default config if no file found
    return Config()


def save_config(config: Config, config_file: Optional[Union[str, Path]] = None) -> None:
    """Save configuration to a JSON file.
    
    Args:
        config: Config object to save.
        config_file: Optional path where to save the config.
    """
    import json
    
    if config_file is None:
        config_file = Path.cwd() / "cli_env_decorator.json"
        
    config_path = Path(config_file)
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config.dict(), f, indent=2)
    except (IOError, OSError) as e:
        raise ConfigFileError(f"Failed to save config to {config_file}: {e}")
