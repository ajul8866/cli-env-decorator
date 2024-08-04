"""Utilities for loading environment variables from various sources."""

import os
from pathlib import Path
from typing import Dict, Optional


def load_env_file(env_file: Optional[Path] = None) -> Dict[str, str]:
    """Load environment variables from a .env file.

    Args:
        env_file: Path to the .env file. If None, looks for .env in current directory.

    Returns:
        Dictionary of loaded environment variables.
    """
    env_vars = {}
    
    if env_file is None:
        env_file = Path('.env')
    
    if not env_file.exists():
        return env_vars
    
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse key=value pairs
                if '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    except (IOError, OSError):
        # If file can't be read, return empty dict
        pass
    
    return env_vars


def get_environment_variables(env_file: Optional[Path] = None) -> Dict[str, str]:
    """Get environment variables from both file and system.

    Variables from the file will override system variables.

    Args:
        env_file: Path to the .env file.

    Returns:
        Combined dictionary of environment variables.
    """
    env_vars = dict(os.environ)
    file_vars = load_env_file(env_file)
    env_vars.update(file_vars)
    return env_vars
