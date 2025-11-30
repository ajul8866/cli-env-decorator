"""Load environment variables and configuration from files."""

from pathlib import Path
from typing import Dict, Optional, Union

from .exceptions import ConfigFileError, EnvFileError
from .io import load_env_file, load_json_file


def load_env_file(file_path: Union[str, Path]) -> Dict[str, str]:
    """Load environment variables from a file.
    
    Args:
        file_path: Path to the environment file (.env format).
        
    Returns:
        Dictionary containing the environment variables.
        
    Raises:
        FileNotFoundError: If the file doesn't exist.
        EnvFileError: If there's an error parsing the file.
    """
    return load_env_file(file_path)


def load_config_file(file_path: Optional[Union[str, Path]] = None) -> Dict:
    """Load configuration from a JSON file.
    
    Args:
        file_path: Path to the config file. If None, will look for 
                  'cli_env_decorator.json' in the current directory.
                  
    Returns:
        Dictionary containing the configuration.
        
    Raises:
        FileNotFoundError: If no config file is found.
        ConfigFileError: If the config file is invalid.
    """
    if file_path is None:
        file_path = Path.cwd() / "cli_env_decorator.json"
    
    try:
        return load_json_file(file_path)
    except FileNotFoundError:
        # For optional config files, return empty dict if not found
        if file_path is None:
            return {}
        raise
