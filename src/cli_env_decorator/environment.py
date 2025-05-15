"""Environment variable management module."""

import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

from .config import Config
from .exceptions import EnvironmentFileError, EnvironmentVariableError
from .loader import EnvironmentLoader
from .io import safe_load_file


class EnvironmentManager:
    """Manages environment variables loading and resolution."""

    def __init__(self, config: Config):
        """Initialize the environment manager.

        Args:
            config: The application configuration object.
        """
        self._config = config
        self._loader = EnvironmentLoader()
        self._env_vars: Dict[str, Any] = {}

    def load_environment(self, env_file_path: Optional[Union[str, Path]] = None) -> None:
        """Load environment variables from the specified file.

        Args:
            env_file_path: Path to the environment file. If None, uses config.

        Raises:
            EnvironmentFileError: If there's an error loading the file.
        """
        if env_file_path:
            env_path = Path(env_file_path)
        elif self._config.env_file:
            env_path = Path(self._config.env_file)
        else:
            raise EnvironmentFileError("No environment file specified")

        if not env_path.exists():
            raise EnvironmentFileError(f"Environment file not found: {env_path}")

        try:
            file_content = safe_load_file(env_path)
            if file_content is None:
                raise EnvironmentFileError(f"Could not read environment file: {env_path}")
            self._env_vars = self._loader.load(file_content)
        except EnvironmentFileError as e:
            raise
        except Exception as e:
            raise EnvironmentFileError(f"Error parsing environment file: {e}") from e

    def resolve_variables(self) -> Dict[str, str]:
        """Resolve the required environment variables.

        Returns:
            A dictionary of resolved environment variables.

        Raises:
            EnvironmentVariableError: If a required variable is not found.
        """
        resolved: Dict[str, str] = {}

        for key in self._config.display_vars:
            value = self._resolve_key(key)
            if value is not None:
                resolved[key] = value
            else:
                raise EnvironmentVariableError(f"Environment variable not found: {key}")

        return resolved

    def _resolve_key(self, key: str) -> Optional[str]:
        """Resolve a single key, supporting nested structures like 'ConnectionStrings:DefaultConnection'.

        Args:
            key: The key to resolve.

        Returns:
            The resolved value or None if not found.
        """
        if ':' in key:
            # Handle nested keys for .NET configuration format
            return self._resolve_nested_key(key)
        else:
            return os.getenv(key) or str(self._env_vars.get(key))

    def _resolve_nested_key(self, key: str) -> Optional[str]:
        """Resolve a nested key like 'ConnectionStrings:DefaultConnection'.

        Args:
            key: The nested key to resolve.

        Returns:
            The resolved value or None if not found.
        """
        parts = key.split(':')
        current = self._env_vars

        try:
            for part in parts:
                if isinstance(current, dict):
                    current = current[part]
                else:
                    return None
            return str(current)
        except (KeyError, TypeError):
            return None

    def get_all_variables(self) -> Dict[str, Any]:
        """Get all loaded environment variables.

        Returns:
            A dictionary of all loaded environment variables.
        """
        return self._env_vars.copy()

    def check_required_vars(self) -> Tuple[bool, list]:
        """Check if all required variables are present.

        Returns:
            A tuple of (all_present, missing_vars)
        """
        missing = []
        for var in self._config.required_vars:
            if self._resolve_key(var) is None:
                missing.append(var)

        return (len(missing) == 0, missing)
