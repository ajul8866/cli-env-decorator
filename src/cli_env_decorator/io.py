"""Utility functions for input/output operations."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional, Union

from .exceptions import ConfigFileError, EnvFileError


def load_text_file(file_path: Union[str, Path]) -> str:
    """Load text content from a file.
    
    Args:
        file_path: Path to the text file.
        
    Returns:
        The content of the file as a string.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        IOError: If the file cannot be read.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except (IOError, OSError) as e:
        raise IOError(f"Error reading file {file_path}: {e}")


def load_env_file(file_path: Union[str, Path]) -> Dict[str, str]:
    """Load and parse a .env file into a dictionary.
    
    Args:
        file_path: Path to the .env file.
        
    Returns:
        Dictionary of environment variables.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        EnvFileError: If the file cannot be parsed.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Environment file not found: {file_path}")
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    except (IOError, OSError) as e:
        raise EnvFileError(f"Error reading environment file {file_path}: {e}")
    
    env_vars = {}
    for line_num, line in enumerate(content.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
            
        if '=' not in line:
            raise EnvFileError(f"Invalid line {line_num} in {file_path}: '{line}' (missing '=')")
            
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"\'')  # Remove quotes
        
        if not key:
            raise EnvFileError(f"Invalid line {line_num} in {file_path}: empty key")
            
        env_vars[key] = value
        
    return env_vars


def load_json_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Load and parse a JSON file.
    
    Args:
        file_path: Path to the JSON file.
        
    Returns:
        Dictionary with the parsed JSON content.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        ConfigFileError: If the file cannot be parsed as JSON.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {file_path}")
        
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ConfigFileError(f"Invalid JSON in config file {file_path}: {e}")
    except (IOError, OSError) as e:
        raise ConfigFileError(f"Error reading config file {file_path}: {e}")


def ensure_dir_exists(dir_path: Union[str, Path]) -> None:
    """Ensure that a directory exists, creating it if necessary.
    
    Args:
        dir_path: Path to the directory.
        
    Raises:
        OSError: If the directory cannot be created.
    """
    path = Path(dir_path)
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise OSError(f"Failed to create directory {dir_path}: {e}")


def get_project_root() -> Path:
    """Get the root directory of the current project.
    
    Returns:
        Path to the project root directory.
    """
    # Start from the current file and go up until we find pyproject.toml or .git
    current = Path(__file__).resolve()
    
    while True:
        if (current / "pyproject.toml").exists() or (current / ".git").exists():
            return current
        parent = current.parent
        if parent == current:  # Reached filesystem root
            return Path.cwd()  # Fallback to current working directory
        current = parent
