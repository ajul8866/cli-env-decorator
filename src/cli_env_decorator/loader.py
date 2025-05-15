"""Configuration file loader."""

import os
from pathlib import Path
from typing import Any, Dict

from .exceptions import LoaderError


class EnvironmentLoader:
    """Loads configuration data from various file formats."""

    def __init__(self):
        """Initialize the loader."""
        self._loaders = {
            '.env': self._load_env,
            '.json': self._load_json,
            '.yaml': self._load_yaml,
            '.yml': self._load_yaml,
        }

    def load(self, content: str) -> Dict[str, Any]:
        """Load content from the given data.

        Args:
            content: The raw content from the config file.

        Returns:
            A dictionary containing the loaded configuration.

        Raises:
            LoaderError: If the file format is not supported.
        """
        if not content.strip():
            return {}
        # Assume .env format for raw string content
        return self._load_env(content)

    def load_from_path(self, file_path: Path) -> Dict[str, Any]:
        """Load configuration from a file path.

        Args:
            file_path: The path to the configuration file.

        Returns:
            A dictionary containing the loaded configuration.

        Raises:
            LoaderError: If the file format is not supported or cannot be loaded.
        """
        suffix = file_path.suffix.lower()
        loader = self._loaders.get(suffix)
        if not loader:
            raise LoaderError(f"Unsupported file format: {suffix}")

        try:
            content = file_path.read_text(encoding='utf-8')
            return loader(content)
        except Exception as e:
            raise LoaderError(f"Error loading file {file_path}: {e}") from e

    def _load_env(self, content: str) -> Dict[str, Any]:
        """Load a .env formatted string.

        Args:
            content: The content of the .env file.

        Returns:
            A dictionary of environment variables.
        """
        env_vars = {}
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue

            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('\'"')
            env_vars[key] = os.path.expandvars(value)

        return env_vars

    def _load_json(self, content: str) -> Dict[str, Any]:
        """Load a JSON formatted string.

        Args:
            content: The content of the JSON file.

        Returns:
            A dictionary from the JSON content.
        """
        import json
        return json.loads(content)

    def _load_yaml(self, content: str) -> Dict[str, Any]:
        """Load a YAML formatted string.

        Args:
            content: The content of the YAML file.

        Returns:
            A dictionary from the YAML content.
        """
        try:
            import yaml
        except ImportError as e:
            raise LoaderError(
                "PyYAML is required for YAML support. Install with: pip install PyYAML"
            ) from e

        return yaml.safe_load(content) or {}
