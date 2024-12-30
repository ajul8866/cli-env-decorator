"""
Environment variable management for CLI Env Decorator.

This module handles loading and filtering environment variables from various sources.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional

from .exceptions import EnvironmentError, ValidationError
from .io import is_file_readable, load_env_file


class Environment:
    """Environment variable manager for the CLI Env Decorator."""

    def __init__(self, env_vars: Dict[str, str]):
        """
        Initialize Environment with a dictionary of variables.

        Args:
            env_vars: Dictionary of environment variables

        Raises:
            ValidationError: If env_vars is not a dictionary or contains invalid values
        """
        self._validate_environment_dict(env_vars)
        self._env_vars = env_vars.copy()  # Make a copy to avoid external modifications

    @classmethod
    def from_file(cls, file_path: str, encoding: str = "utf-8") -> Environment:
        """
        Load environment variables from a file.

        Args:
            file_path: Path to the file containing environment variables
            encoding: File encoding, defaults to utf-8

        Returns:
            Environment instance with loaded variables

        Raises:
            EnvironmentError: If the file cannot be read or parsed
            ValidationError: If the file path is invalid
        """
        if not file_path or not isinstance(file_path, str):
            raise ValidationError("File path must be a non-empty string")

        path_obj = Path(file_path)

        if not is_file_readable(path_obj):
            raise EnvironmentError(f"File is not readable: {file_path}")

        try:
            env_vars = load_env_file(path_obj, encoding=encoding)
            return cls(env_vars)
        except Exception as e:
            raise EnvironmentError(f"Error loading environment from {file_path}: {e}")

    @classmethod
    def from_current_env(cls, prefix: Optional[str] = None) -> Environment:
        """
        Load environment variables from the current process environment.

        Args:
            prefix: Optional prefix to filter variables (e.g., "APP_")

        Returns:
            Environment instance with filtered variables
        """
        env_vars = dict(os.environ)

        if prefix:
            env_vars = {k: v for k, v in env_vars.items() if k.startswith(prefix)}

        return cls(env_vars)

    def get_filtered(self, keys: List[str], group_separator: str = ":") -> Dict[str, str]:
        """
        Get a dictionary of filtered environment variables.

        Args:
            keys: List of keys to include in the result
            group_separator: Character used to separate groups in variable names

        Returns:
            Dictionary of filtered environment variables

        Raises:
            ValidationError: If keys or group_separator are invalid
        """
        # Validate inputs
        if not isinstance(keys, list):
            raise ValidationError("Keys must be a list")

        if not all(isinstance(key, str) for key in keys):
            raise ValidationError("All keys must be strings")

        if not isinstance(group_separator, str):
            raise ValidationError("Group separator must be a string")

        result = {}
        for key in keys:
            # Handle .NET-style grouped variables
            if group_separator in key:
                # For .NET style like "ConnectionStrings:DefaultConnection"
                # Find the closest match in environment variables
                best_match = None
                best_match_len = 0

                for env_key in self._env_vars:
                    if env_key.startswith(key):
                        # Check if this is a better match (more specific)
                        if len(env_key) > best_match_len:
                            best_match = env_key
                            best_match_len = len(env_key)

                if best_match:
                    result[key] = self._env_vars[best_match]
            elif key in self._env_vars:
                # Direct match
                result[key] = self._env_vars[key]

        return result

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get a specific environment variable.

        Args:
            key: Environment variable key
            default: Default value if key is not found

        Returns:
            The value of the environment variable or default
        """
        return self._env_vars.get(key, default)

    def set(self, key: str, value: str) -> None:
        """
        Set an environment variable.

        Args:
            key: Environment variable key
            value: Environment variable value

        Raises:
            ValidationError: If key or value are invalid
        """
        if not isinstance(key, str) or not key:
            raise ValidationError("Key must be a non-empty string")

        if not isinstance(value, str):
            raise ValidationError("Value must be a string")

        self._env_vars[key] = value

    def keys(self) -> List[str]:
        """
        Get all environment variable keys.

        Returns:
            List of all keys
        """
        return list(self._env_vars.keys())

    def items(self) -> List[tuple]:
        """
        Get all environment variable key-value pairs.

        Returns:
            List of (key, value) tuples
        """
        return list(self._env_vars.items())

    def to_dict(self) -> Dict[str, str]:
        """
        Get a copy of the environment variables as a dictionary.

        Returns:
            Dictionary of environment variables
        """
        return self._env_vars.copy()

    def _validate_environment_dict(self, env_vars: Dict[str, str]) -> None:
        """
        Validate environment variables dictionary.

        Args:
            env_vars: Dictionary to validate

        Raises:
            ValidationError: If env_vars is not a valid dictionary of strings
        """
        if not isinstance(env_vars, dict):
            raise ValidationError(f"Environment variables must be a dictionary, got {type(env_vars).__name__}")

        for key, value in env_vars.items():
            if not isinstance(key, str):
                raise ValidationError(f"All environment variable keys must be strings, got {type(key).__name__}")

            if not isinstance(value, str):
                raise ValidationError(f"All environment variable values must be strings, got {type(value).__name__}")
