"""Environment configuration management module.

This module provides functionality to manage environment configuration,
including loading, validation, and updates for the CLI environment decorator.
"""

import os
import stat
from pathlib import Path
from typing import Dict, Any, Optional, Union

from cli_env_decorator.config import ConfigManager


class EnvironmentManager:
    """Manages environment variables and configuration for the CLI decorator."""

    def __init__(self, config_manager: Optional[ConfigManager] = None):
        """Initialize the environment manager.

        Args:
            config_manager: Optional config manager instance.
                          If None, creates a new instance.
        """
        self.config_manager = config_manager or ConfigManager()
        self._env_vars: Dict[str, str] = {}
        self._load_environment()

    def _load_environment(self) -> None:
        """Load environment variables from various sources.

        This method loads environment variables in the following order:
        1. From .env file if it exists
        2. From the current process environment
        3. Any additional sources specified in configuration
        """
        # Load from .env file if it exists
        env_file = Path('.env')
        if env_file.exists():
            self._load_from_file(env_file)

        # Load from current environment (override file values)
        self._env_vars.update(os.environ)

    def _load_from_file(self, file_path: Path) -> None:
        """Load environment variables from a file.

        Args:
            file_path: Path to the environment file.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        # Remove quotes if present
                        value = value.strip('\'"')
                        self._env_vars[key.strip()] = value
        except (OSError, UnicodeDecodeError) as e:
            print(f"Warning: Could not load {file_path}: {e}")

    def get(self, key: str, default: Optional[Any] = None) -> Optional[str]:
        """Get an environment variable value.

        Args:
            key: The environment variable key.
            default: Default value if not found.

        Returns:
            The environment variable value or default.
        """
        return self._env_vars.get(key, default)

    def set(self, key: str, value: str) -> None:
        """Set an environment variable.

        Args:
            key: The environment variable key.
            value: The value to set.
        """
        self._env_vars[key] = value
        os.environ[key] = value

    def update(self, env_dict: Dict[str, str]) -> None:
        """Update multiple environment variables.

        Args:
            env_dict: Dictionary of environment variables to update.
        """
        for key, value in env_dict.items():
            self.set(key, value)

    def get_all(self) -> Dict[str, str]:
        """Get all environment variables.

        Returns:
            Dictionary of all environment variables.
        """
        return self._env_vars.copy()

    def save_to_file(self, file_path: Union[str, Path], mode: int = 0o600) -> None:
        """Save current environment variables to a file.

        Args:
            file_path: Path to save the environment file.
            mode: File permission mode (default: 0o600 - read/write for owner only).
        """
        file_path = Path(file_path)
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                for key, value in sorted(self._env_vars.items()):
                    # Quote values if they contain spaces or special characters
                    if any(c in value for c in ' \t"\'$'): 
                        value = f'"{value}"'
                    f.write(f"{key}={value}\n")
            
            # Set file permissions
            os.chmod(file_path, mode)
        except OSError as e:
            raise OSError(f"Failed to save environment file: {e}")

    def validate_variables(self, required_vars: list) -> Dict[str, bool]:
        """Validate that required environment variables are set.

        Args:
            required_vars: List of required environment variable keys.

        Returns:
            Dictionary mapping variable names to validation status.
        """
        validation_result = {}
        for var in required_vars:
            validation_result[var] = bool(self._env_vars.get(var))
        return validation_result

    def filter_variables(self, pattern: str) -> Dict[str, str]:
        """Filter environment variables by pattern.

        Args:
            pattern: Pattern to match variable keys (supports * wildcard).

        Returns:
            Dictionary of matching environment variables.
        """
        import fnmatch
        filtered = {}
        for key, value in self._env_vars.items():
            if fnmatch.fnmatch(key, pattern):
                filtered[key] = value
        return filtered

    def get_grouped_variables(self, group_prefix: str) -> Dict[str, Dict[str, str]]:
        """Get variables grouped by a prefix (e.g., for .NET configuration).

        Args:
            group_prefix: The prefix to group variables by (e.g., 'ConnectionStrings').

        Returns:
            Dictionary with groups as keys and variable dictionaries as values.
        """
        grouped = {}
        separator = ':'
        
        for key, value in self._env_vars.items():
            if separator in key:
                parts = key.split(separator, 1)
                if parts[0] == group_prefix:
                    subgroup = parts[1]
                    if group_prefix not in grouped:
                        grouped[group_prefix] = {}
                    grouped[group_prefix][subgroup] = value
        return grouped

    def reload(self) -> None:
        """Reload environment variables from sources."""
        self._env_vars.clear()
        self._load_environment()
