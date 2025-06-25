"""Environment variable management."""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional

from .exceptions import EnvFileNotFoundError, InvalidEnvFileError
from .io import read_file


def expand_env_vars(value: str) -> str:
    """Expand environment variables in a string."""
    # Handle ${VAR} and $VAR patterns
    def replace_var(match):
        var_name = match.group(1) if match.group(1) else match.group(2)
        return os.getenv(var_name, '')
    
    # Pattern matches either ${VAR} or $VAR
    pattern = r'\${([^}]+)}|\$([A-Za-z_][A-Za-z0-9_]*)'
    return re.sub(pattern, replace_var, value)


def load_env_file(file_path: Path) -> Dict[str, str]:
    """Load environment variables from a file.
    
    Args:
        file_path: Path to the environment file
        
    Returns:
        Dictionary of environment variables
        
    Raises:
        EnvFileNotFoundError: If file doesn't exist
        InvalidEnvFileError: If file format is invalid
    """
    if not file_path.exists():
        raise EnvFileNotFoundError(f"Environment file not found: {file_path}")
    
    env_vars: Dict[str, str] = {}
    
    try:
        content = read_file(file_path)
        
        # Parse each line
        for line_num, line in enumerate(content.split('\n'), 1):
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue
                
            # Check for variable assignment
            if '=' not in line:
                continue  # Skip lines without assignments
                
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip()
            
            # Remove quotes if present
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]
            
            # Expand environment variables
            value = expand_env_vars(value)
            
            env_vars[key] = value
            
    except Exception as e:
        raise InvalidEnvFileError(f"Error parsing env file at line {line_num}: {e}") from e
    
    return env_vars


def get_env_vars(
    env_file: Optional[Path] = None,
    keys: Optional[List[str]] = None,
    group_filter: Optional[str] = None,
    debug: bool = False
) -> Dict[str, str]:
    """Get environment variables from file and/or system.
    
    Args:
        env_file: Optional path to env file
        keys: Optional list of specific keys to retrieve
        group_filter: Optional group filter (e.g., "ConnectionStrings")
        debug: If True, return all environment variables from the file
        
    Returns:
        Dictionary of environment variables
    """
    result: Dict[str, str] = {}
    
    # Load from file if specified
    file_vars: Dict[str, str] = {}
    if env_file:
        try:
            file_vars = load_env_file(env_file)
        except (EnvFileNotFoundError, InvalidEnvFileError) as e:
            if debug:  # Include errors in debug mode but don't fail
                file_vars = {"ERROR": str(e)}
            else:
                raise
    
    # Apply filters
    if debug:
        # In debug mode, show all variables from the file
        result = file_vars.copy()
        # Also include requested keys if they exist in system env
        if keys:
            for key in keys:
                if key in os.environ and key not in result:
                    result[key] = os.environ[key]
    else:
        # Normal mode: filter based on keys and/or group
        all_vars = {**os.environ, **file_vars}
        
        if keys:
            # Filter by specific keys
            for key in keys:
                if key in all_vars:
                    result[key] = all_vars[key]
                elif group_filter:
                    # Try to find key in group format
                    group_key = f"{group_filter}:{key}"
                    if group_key in all_vars:
                        result[group_key] = all_vars[group_key]
        elif group_filter:
            # Filter by group prefix
            prefix = f"{group_filter}:"
            for key, value in all_vars.items():
                if key.startswith(prefix):
                    result[key] = value
    
    return result


def get_all_env_vars(env_file: Optional[Path] = None) -> Dict[str, str]:
    """Get all environment variables from both system and file.
    
    Args:
        env_file: Optional path to env file
        
    Returns:
        Dictionary of all environment variables, with file vars taking precedence
    """
    all_vars = dict(os.environ)
    
    if env_file:
        file_vars = load_env_file(env_file)
        # File variables take precedence over system ones
        all_vars.update(file_vars)
    
    return all_vars
