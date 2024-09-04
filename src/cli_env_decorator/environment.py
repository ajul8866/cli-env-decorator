"""Environment variable management module."""

import os
from pathlib import Path
from typing import Any, Dict, Optional, Union

from .loader import FileLoader
from .renderer import StringRenderer


class EnvironmentManager:
    """Manages environment variables from multiple sources."""

    def __init__(self, env_file: Optional[Union[str, Path]] = None):
        """Initialize the environment manager.

        Args:
            env_file: Path to the environment file to load.
        """
        self.env_file = Path(env_file) if env_file else None
        self._loader = FileLoader()
        self._renderer = StringRenderer()
        self._env_vars: Dict[str, str] = {}

    def load_env_file(self, file_path: Optional[Union[str, Path]] = None) -> None:
        """Load environment variables from a file.

        Args:
            file_path: Path to the environment file. If None, uses the instance's env_file.
        """
        path = Path(file_path) if file_path else self.env_file
        if not path or not path.exists():
            return

        try:
            self._env_vars.update(self._loader.load_env_file(path))
        except Exception as e:
            raise ValueError(f"Failed to load environment file '{path}': {e}")

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get an environment variable value.

        Args:
            key: The environment variable key.
            default: Default value if the key is not found.

        Returns:
            The environment variable value or default.
        """
        return self._env_vars.get(key, os.getenv(key, default))

    def render(self, template: str, **kwargs: Any) -> str:
        """Render a template with environment variables.

        Args:
            template: The template string to render.
            **kwargs: Additional variables for rendering.

        Returns:
            The rendered string.
        """
        render_vars = {**self._env_vars, **kwargs}
        return self._renderer.render(template, **render_vars)

    def update(self, env_vars: Dict[str, str]) -> None:
        """Update the environment variables.

        Args:
            env_vars: Dictionary of environment variables to add/update.
        """
        self._env_vars.update(env_vars)

    def clear(self) -> None:
        """Clear all loaded environment variables."""
        self._env_vars.clear()
