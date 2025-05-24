"""Loads environment variables from various sources."""

import os
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Union

from cli_env_decorator.exceptions import FileLoadError

try:
    from dotenv import dotenv_values, load_dotenv
except ImportError:
    load_dotenv = None
    dotenv_values = None


class EnvLoader:
    """Handles loading environment variables from .env files."""

    @staticmethod
    def load_file(file_path: Union[str, Path]) -> bool:
        """Load environment variables from a file into os.environ.

        Args:
            file_path: Path to the environment file (e.g., .env)

        Returns:
            True if loading was attempted, False if dotenv library is not available.

        Raises:
            FileLoadError: If the file cannot be loaded.
        """
        if load_dotenv is None:
            return False
        
        path = Path(file_path)
        if not path.is_file():
            raise FileLoadError(f"Environment file not found: {file_path}")
        
        try:
            load_dotenv(path, override=True)
            return True
        except Exception as e:
            raise FileLoadError(f"Failed to load environment file {file_path}: {e}")

    @staticmethod
    def get_vars_from_file(file_path: Union[str, Path]) -> Dict[str, Optional[str]]:
        """Read environment variables from a file without loading them.

        Args:
            file_path: Path to the environment file

        Returns:
            Dictionary of key-value pairs from the file.

        Raises:
            FileLoadError: If the file cannot be loaded.
        """
        if dotenv_values is None:
            raise FileLoadError(
                "The 'python-dotenv' package is required to load .env files. "
                "Please install it with 'pip install python-dotenv'."
            )
        
        path = Path(file_path)
        if not path.is_file():
            raise FileLoadError(f"Environment file not found: {file_path}")
        
        try:
            return dotenv_values(path)
        except Exception as e:
            raise FileLoadError(f"Failed to read environment file {file_path}: {e}")


class EnvironmentResolver:
    """Resolves environment variables, handling .NET-style nested keys."""

    @staticmethod
    def get(key: str, default: Any = None) -> Optional[str]:
        """Get an environment variable value, supporting .NET-style keys.

        Args:
            key: The environment variable key (e.g., 'API_KEY' or 'ConnectionStrings:DefaultConnection')
            default: Default value if key is not found

        Returns:
            The environment variable value or default
        """
        if ':' in key:
            parts = key.split(':')
            base_key = parts[0]
            nested_key = ':'.join(parts[1:])
            
            base_value = os.environ.get(base_key, '')
            if not base_value:
                return default
            
            try:
                import json
                data = json.loads(base_value)
            except (json.JSONDecodeError, TypeError):
                # Not a JSON value, can't resolve nested key
                return default
            
            try:
                for part in nested_key.split(':'):
                    data = data[part]
                return str(data) if data is not None else default
            except (KeyError, TypeError):
                return default
        else:
            return os.environ.get(key, default)

    @staticmethod
    def get_all(keys: list) -> Dict[str, Optional[str]]:
        """Get multiple environment variable values.

        Args:
            keys: List of environment variable keys

        Returns:
            Dictionary of key-value pairs
        """
        return {key: EnvironmentResolver.get(key) for key in keys}

    @staticmethod
    def get_matching(prefix: str) -> Dict[str, Optional[str]]:
        """Get all environment variables with a specific prefix.

        Args:
            prefix: The prefix to match (e.g., 'APP_')

        Returns:
            Dictionary of matching key-value pairs
        """
        return {
            key: EnvironmentResolver.get(key)
            for key in os.environ
            if key.startswith(prefix)
        }


class CompositeEnvSource:
    """Combines multiple environment sources (file, system env) for lookups."""

    def __init__(self, file_path: Optional[Union[str, Path]] = None):
        """Initialize the composite source.

        Args:
            file_path: Optional path to a .env file to load
        """
        self._file_vars: Dict[str, Optional[str]] = {}
        if file_path:
            try:
                self._file_vars = EnvLoader.get_vars_from_file(file_path)
            except FileLoadError:
                # Don't fail initialization, just proceed without file vars
                pass

    def get(self, key: str, default: Any = None) -> Optional[str]:
        """Get a variable from the combined sources.

        Checks in order: loaded file variables, then os.environ.

        Args:
            key: The environment variable key
            default: Default value if key is not found

        Returns:
            The environment variable value or default
        """
        if key in self._file_vars:
            return self._file_vars[key]
        return EnvironmentResolver.get(key, default)

    def as_dict(self) -> Dict[str, Optional[str]]:
        """Return the combined environment as a dictionary.

        Note: This will not resolve .NET-style nested keys.
        It provides a flat view of available keys.

        Returns:
            A dictionary representing the environment variables
        """
        combined: Dict[str, Optional[str]] = {}
        # Start with file variables
        combined.update(self._file_vars)
        # Update with system environment, overriding file values
        combined.update(os.environ)
        return combined

    def __contains__(self, key: str) -> bool:
        """Check if a key exists in any of the sources."""
        return key in self._file_vars or EnvironmentResolver.get(key) is not None

    def keys(self):
        """Get all available keys from combined sources."""
        file_keys = set(self._file_vars.keys())
        env_keys = set(os.environ.keys())
        return list(file_keys.union(env_keys))

    def items(self):
        """Get all key-value pairs from the combined sources."""
        combined = self.as_dict()
        return combined.items()

    def __getitem__(self, key: str) -> Optional[str]:
        """Dictionary-style access to environment variables."""
        value = self.get(key)
        if value is None:
            raise KeyError(key)
        return value
