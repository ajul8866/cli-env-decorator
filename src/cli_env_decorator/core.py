"""Core functionality for the CLI environment decorator."""
from pathlib import Path
from typing import Dict, Any, Optional, Set

from cli_env_decorator.config import load_config
from cli_env_decorator.exceptions import FileLoadError
from cli_env_decorator.loader import load_dotenv, get_env_file_path
from cli_env_decorator.renderer import Renderer
from cli_env_decorator.terminal import TerminalManager


def flatten_dict(
    data: Dict[str, Any],
    parent_key: str = "",
    separator: str = ":",
) -> Dict[str, str]:
    """Flatten a nested dictionary into a single level.

    Args:
        data: The dictionary to flatten
        parent_key: The parent key for nested items
        separator: The separator to use between keys

    Returns:
        A flattened dictionary with string keys and values
    """
    items: list[tuple[str, str]] = []
    for key, value in data.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_dict(value, new_key, separator=separator).items())
        else:
            items.append((new_key, str(value)))
    return dict(items)


def filter_environment(
    env_vars: Dict[str, Any],
    include_keys: Optional[Set[str]] = None,
    exclude_keys: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    """Filter environment variables based on include/exclude lists.

    Args:
        env_vars: Dictionary of environment variables
        include_keys: Set of keys to include (None means all)
        exclude_keys: Set of keys to exclude

    Returns:
        Filtered dictionary of environment variables
    """
    if include_keys is None and exclude_keys is None:
        return env_vars

    result = {}
    for key, value in env_vars.items():
        if include_keys is not None and key not in include_keys:
            continue
        if exclude_keys is not None and key in exclude_keys:
            continue
        result[key] = value

    return result


class EnvironmentDecorator:
    """Main class for the CLI environment decorator."""

    def __init__(
        self,
        config_file: Optional[Path | str] = None,
        env_file: Optional[Path | str] = None,
    ) -> None:
        """Initialize the decorator.

        Args:
            config_file: Path to the configuration file
            env_file: Path to the environment file
        """
        self.config = load_config(config_file)
        self.env_vars: Dict[str, Any] = {}
        self.renderer = None
        self.terminal = None
        self.renderer = Renderer(self.config)
        self.terminal = TerminalManager()

        # Load environment variables if specified
        if env_file:
            self.load_environment(env_file)

    def load_environment(self, env_file: Optional[Path | str] = None) -> None:
        """Load environment variables from a file.

        Args:
            env_file: Path to the environment file
        """
        try:
            if env_file:
                env_path = get_env_file_path(env_file)
            else:
                env_path = get_env_file_path()

            loaded_vars = load_dotenv(env_path)
            # Flatten nested variables for filtering
            flat_vars = flatten_dict(loaded_vars)
            # Apply filters
            self.env_vars = filter_environment(
                flat_vars,
                set(self.config.include_keys),
                set(self.config.exclude_keys),
            )
        except (FileNotFoundError, FileLoadError):
            # Silently continue if no env file is found or can't be loaded
            pass

    def display(self) -> None:
        """Display the environment variables in the terminal."""
        if not self.env_vars:
            return

        # Render the decoration
        content = self.renderer.render(self.env_vars)
        if content:
            # Write to terminal
            self.terminal.write(content)

    def run(self) -> None:
        """Run the decorator."""
        self.display()
