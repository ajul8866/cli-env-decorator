"""Core module for loading and parsing environment files."""

import os
from typing import Dict, List, Optional, Tuple


class EnvFileParseError(Exception):
    """Custom exception for errors during env file parsing."""
    pass


def load_env_file(file_path: str) -> Dict[str, str]:
    """
    Load key-value pairs from a specified environment file.

    Supports basic .env file format with comments and common edge cases.
    Lines starting with '#' are treated as comments.
    Empty lines are ignored.
    Variables without an assigned value are ignored.

    Args:
        file_path: The absolute or relative path to the environment file.

    Returns:
        A dictionary containing the key-value pairs from the file.

    Raises:
        FileNotFoundError: If the specified file_path does not exist.
        IsADirectoryError: If the file_path points to a directory.
        EnvFileParseError: If a line in the file is malformed.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Environment file not found at: {file_path}")
    
    if not os.path.isfile(file_path):
        raise IsADirectoryError(f"Specified path is a directory, not a file: {file_path}")

    env_vars = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                line = line.strip()

                # Ignore comments and empty lines
                if not line or line.startswith('#'):
                    continue

                # Split on the first '=' to get key and value
                if '=' not in line:
                    raise EnvFileParseError(
                        f"Invalid line in env file '{file_path}' at line {i}: '{line}'. "
                        "Expected a key-value pair separated by '='."
                    )
                
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove optional surrounding quotes from value
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]

                if key:  # Ensure key is not empty after stripping
                    env_vars[key] = value

    except OSError as e:
        raise FileNotFoundError(f"Could not read environment file at: {file_path}") from e
    
    return env_vars


def get_filtered_vars(
    env_vars: Dict[str, str], 
    keys_to_show: List[str]
) -> Dict[str, str]:
    """
    Filter a dictionary of environment variables to include only specific keys.

    Args:
        env_vars: The full dictionary of loaded environment variables.
        keys_to_show: A list of keys to include in the output.

    Returns:
        A new dictionary containing only the variables specified in keys_to_show.
        Keys not found in env_vars are simply ignored.
    """
    return {key: env_vars.get(key) for key in keys_to_show if key in env_vars}


def group_dotnet_keys(
    env_vars: Dict[str, str], 
    group_prefix: str
) -> Dict[str, Dict[str, str]]:
    """
    Group .NET-style configuration keys (e.g., 'ConnectionStrings__DefaultConnection').

    This function transforms flat keys into a nested dictionary structure.

    Args:
        env_vars: A dictionary of environment variables, potentially with
                  .NET-style keys using '__' or ':' as a separator.
        group_prefix: The prefix of the group to extract (e.g., 'ConnectionStrings').
                      Only keys starting with this prefix will be grouped.

    Returns:
        A dictionary where the top-level key is the group_prefix, and its value
        is another dictionary containing the grouped key-value pairs.
    """
    grouped_vars: Dict[str, Dict[str, str]] = {}
    for key, value in env_vars.items():
        # Check if the key should be grouped
        separator = '__' if '__' in key else ':'
        parts = key.split(separator)
        
        if len(parts) > 1 and parts[0] == group_prefix:
            if group_prefix not in grouped_vars:
                grouped_vars[group_prefix] = {}
            # The grouped key is the part after the prefix
            grouped_key = separator.join(parts[1:])
            grouped_vars[group_prefix][grouped_key] = value
            
    return grouped_vars


def resolve_env_var_value(value: str) -> str:
    """
    Resolve environment variable substitutions like ${VAR_NAME}.

    If a value contains a substring of the form ${VAR_NAME}, it will be
    replaced by the value of the environment variable VAR_NAME. If the
    environment variable is not set, it will be replaced with an empty string.

    Args:
        value: The string value from the env file.

    Returns:
        The resolved string with substitutions applied.
    """
    if '${' not in value:
        return value
    
    start = value.find('${')
    end = value.find('}', start + 2)
    
    while start != -1 and end != -1:
        env_var_name = value[start + 2:end]
        replacement = os.getenv(env_var_name, '')
        value = value[:start] + replacement + value[end + 1:]
        
        # Look for the next substitution
        start = value.find('${', start)
        end = value.find('}', start + 2)

    return value
