"""Environment variable loader functionality."""

import os
from pathlib import Path
from typing import Dict, List, Optional, Union

from .config import DecoratorConfig, ConfigLoader, ConfigError
from .defaults import DEFAULT_SOURCE_FILE
from .environment import EnvironmentLoader
from .exceptions import FileError


class EnvLoader:
    """Handles loading environment variables from various sources."""

    def __init__(self, config: Optional[DecoratorConfig] = None) -> None:
        self.config = config or ConfigLoader.load()
        self._env_loader = EnvironmentLoader(self.config.environment.source)
        self._cache: Optional[Dict[str, str]] = None

    def reload(self) -> None:
        """Reloads environment variables from the source."""
        self._cache = None

    def load_env_vars(self) -> Dict[str, str]:
        """Loads and caches environment variables from the configured source."""
        if self._cache is not None:
            return self._cache

        try:
            source_file = self.config.environment.source
            if not source_file.exists():
                raise FileError(
                    f"Source file not found: {source_file}",
                    details={"path": str(source_file)}
                )

            loaded_vars = self._env_loader.load()
            self._cache = loaded_vars
            return self._cache

        except ConfigError as e:
            raise FileError(
                f"Failed to load environment variables: {e.message}",
                details=e.details
            ) from e
        except OSError as e:
            raise FileError(
                f"File system error accessing source file: {e.strerror}",
                details={"path": str(self.config.environment.source), "error": str(e)}
            ) from e

    def get_display_vars(self) -> Dict[str, str]:
        """Filters and prepares variables for display based on configuration."""
        all_vars = self.load_env_vars()
        display_vars = {}

        for key_pattern in self.config.display.keys:
            if ":" in key_pattern:
                # Handle .NET-style grouping
                group, subkey = key_pattern.split(":", 1)
                for var_key, var_value in all_vars.items():
                    if var_key.startswith(group + "__"):
                        actual_subkey = var_key[len(group) + 2:]
                        if actual_subkey == subkey:
                            display_vars[key_pattern] = var_value
                            break
            else:
                # Handle simple key matching
                if key_pattern in all_vars:
                    display_vars[key_pattern] = all_vars[key_pattern]

        return display_vars
