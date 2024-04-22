"""Core functionality for the CLI environment decorator."""

import os
from typing import Dict, Tuple, Optional

from .config import load_config
from .loader import load_env_vars


class EnvDecorator:
    """Manages the fetching, parsing, and formatting of environment variables."""

    def __init__(self, config_path: Optional[str] = None):
        """Initializes the decorator with configuration.

        Args:
            config_path: Optional path to a configuration file.
                        If None, defaults to searching for .env-decorator.json.
        """
        self._config = load_config(config_path)
        self._display_vars: Dict[str, str] = {}
        self._loaded = False

    def load(self, env_file: Optional[str] = None) -> None:
        """Loads and processes environment variables.

        Reads variables from the specified environment file and the system,
        then filters and formats them based on the configuration.

        Args:
            env_file: Optional path to the environment file (e.g., .env).
                      If None, only existing environment variables are used.
        """
        # Load all available environment variables from the file and system
        all_vars = load_env_vars(env_file)
        
        # Filter based on the 'variables' list in the configuration
        raw_vars = {
            var_name: os.environ.get(var_name) or all_vars.get(var_name)
            for var_name in self._config.variables
        }
        
        # Filter out any variables that were not found
        found_vars = {k: v for k, v in raw_vars.items() if v is not None}
        
        # Format the key-value pairs for display
        formatted_vars = []
        for key, value in found_vars.items():
            formatted_vars.append(self._format_pair(key, value))
        
        # Join the formatted pairs into the final display string
        self._display_vars['display_string'] = self._config.separator.join(formatted_vars)
        self._loaded = True

    def _format_pair(self, key: str, value: str) -> str:
        """Formats a key-value pair according to the display rules.

        Args:
            key: The raw key of the environment variable.
            value: The value of the environment variable.

        Returns:
            A formatted string for the pair.
        """
        display_key = key
        # Apply .NET grouping formatting (e.g., ConnectionStrings__DefaultConnection)
        if self._config.dotnet_grouping and '__' in key:
            display_key = key.replace('__', ':')

        # Apply truncation to the value if configured
        display_value = value
        max_len = self._config.value_max_length
        if max_len is not None and len(display_value) > max_len:
            display_value = display_value[:max_len] + '...'
        
        return f'{display_key}={display_value}'

    @property
    def display_string(self) -> str:
        """Gets the formatted string for display.

        Returns:
            The formatted environment variables string.
            Returns an empty string if variables have not been loaded.
        """
        if not self._loaded:
            return ""
        return self._display_vars.get('display_string', '')
