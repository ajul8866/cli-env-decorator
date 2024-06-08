"""
Command-line interface for the cli-env-decorator tool.
"""

from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from typing import List, Optional

from .config import Config
from .decorator import Decorator, _handle_decorator_exception


def _run_command(command: List[str]) -> int:
    """
    Execute a given command and return its exit code.

    Args:
        command: The command and its arguments as a list of strings.

    Returns:
        The exit code of the process.
    """
    try:
        # Use os.execvp to replace the current process with the new one.
        # This ensures the decorator is cleaned up correctly on exit.
        os.execvp(command[0], command)
    except OSError as e:
        print(f"Error: Failed to execute command '{command[0]}': {e}", file=sys.stderr)
        return e.errno


def main() -> None:
    """
    Main entry point for the CLI tool.

    It parses command-line arguments, sets up the environment,
    applies the terminal decoration, and executes the target command.
    """
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables in a terminal footer while running a command.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="The command to run with the decorated environment.",
    )
    parser.add_argument(
        "--config",
        "-c",
        dest="config_file",
        metavar="FILE",
        help="Path to the configuration file (default: .env-decorator.json).",
    )
    parser.add_argument(
        "--env",
        "-e",
        dest="env_file",
        metavar="FILE",
        help="Path to the environment file (default: .env).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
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

    # Use the decorator as a context manager
    @_handle_decorator_exception
    def execute_and_decorate():
        # The decorator's __enter__ will apply the decoration.
        # The command is then executed in the decorated environment.
        # The decorator's __exit__ will automatically clear the decoration.
        with Decorator(config):
            # Execute the command and replace the current process
            # This will trigger the __exit__ of the decorator context manager
            # when the command finishes.
            _run_command(args.command)

    execute_and_decorate()
