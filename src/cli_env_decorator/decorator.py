"""
Manages the application and removal of the terminal decoration.
"""

from __future__ import annotations

import sys
from typing import Dict, Optional

from .config import Config
from .environment import Environment
from .terminal import Display


class Decorator:
    """
    Manages the decoration process for a terminal.

    This class is the main controller that uses the Environment, Config,
    and Display components to read and display environment variables.
    """

    def __init__(self, config: Optional[Config] = None):
        self._config: Config = config or Config()
        self._display: Display = Display(self._config)
        self._active_decoration_id: Optional[int] = None

    def apply(self, env_vars: Dict[str, str]) -> None:
        """
        Apply the decoration to the terminal with the given environment variables.

        Args:
            env_vars: The environment variables to display.
        """
        self.clear()  # Ensure any old decoration is removed

        # Filter the environment variables based on the configuration
        display_vars = {
            key: val
            for key, val in env_vars.items()
            if self._config.should_display(key)
        }
        
        if not display_vars:
            # Nothing to display, so do nothing
            return

        # Apply the new decoration and store its ID
        decoration_id = self._display.display(
            self._config.get_format(), display_vars
        )
        self._active_decoration_id = decoration_id

    def clear(self) -> None:
        """
        Clear the current decoration from the terminal if it exists.
        """
        if self._active_decoration_id is not None:
            self._display.clear(self._active_decoration_id)
            self._active_decoration_id = None

    def __enter__(self):
        # Context manager entry: load environment and apply decoration
        env = Environment(self._config.env_file)
        all_vars = env.get_all()
        self.apply(all_vars)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Context manager exit: clear the decoration
        self.clear()
        # Do not suppress exceptions
        return False


def _handle_decorator_exception(func):
    """Decorator to handle exceptions from the Decorator class gracefully."""

    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(
                f"Error: cli-env-decorator failed - {e}",
                file=sys.stderr,
            )
            sys.exit(1)

    return wrapper


def run_decorator() -> None:
    """
    Entry point to run the decoration process from command line arguments.

    This function parses arguments, creates a Config and Decorator, and then
    uses the decorator as a context manager. It is designed to be used as
    a command-line tool.
    """
    import argparse

    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables in a terminal footer.",
    )
    parser.add_argument(
        "command",
        nargs="+",
        help="The command to run with the decorated environment.",
    )
    parser.add_argument(
        "--config",
        "-c",
        dest="config_file",
        help="Path to the configuration file.",
    )
    parser.add_argument(
        "--env",
        "-e",
        dest="env_file",
        help="Path to the environment file (.env).",
    )

    args = parser.parse_args()

    if not args.command:
        parser.error("A command to execute is required.")

    try:
        config = Config.from_file(args.config_file) if args.config_file else Config()
        if args.env_file:
            config.env_file = args.env_file
    except Exception as e:
        print(f"Error loading configuration: {e}", file=sys.stderr)
        sys.exit(1)

    with _handle_decorator_exception(Decorator(config)):
        # This is a placeholder for now; actual command execution
        # will be implemented in the cli module.
        pass


if __name__ == "__main__":
    run_decorator()
