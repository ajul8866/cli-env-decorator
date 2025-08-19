"""Command Line Interface for the CLI Env Decorator."""

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .config import ConfigManager
from .decorator import CommandDecorator
from .environment import EnvironmentManager
from .exceptions import ConfigError, EnvFileError
from .formatter import Formatter
from .io import IOManager
from .terminal import TerminalManager
from .models import EnvEntry


def parse_arguments(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Run a command with an environment footer displayed in the terminal.",
    )

    parser.add_argument(
        "command",
        nargs="*",
        help="The command to execute after displaying the environment footer.",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        help="Path to the configuration file (e.g., .env-decorator.yaml).",
        metavar="FILE",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        help="Path to the environment file to read from (e.g., .env). Overrides config.",
        metavar="FILE",
    )
    parser.add_argument(
        "-k",
        "--keys",
        nargs="*",
        help="A space-separated list of specific environment keys to display. Overrides config.",
        metavar="KEY",
    )
    parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Display all loaded environment variables. Overrides config.",
    )
    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="List available environment variables from the source file and exit.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",  # This should be dynamically managed
    )

    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """Main entry point for the CLI application."""
    args = parse_arguments(argv)
    io_manager = IOManager()

    try:
        # 1. Load configuration
        config_manager = ConfigManager()
        config = config_manager.load_config(args.config)

        # 2. Override config with command-line arguments
        env_file_path = args.env_file or config.env_file_path
        display_keys = args.keys if args.keys is not None else config.display_keys
        display_all = args.all or config.display_all
        formatter = Formatter(style=config.style)

        if not env_file_path:
            io_manager.error(
                "No environment file specified. Use --env-file or set it in the config."
            )
            return 1

        # 3. Load environment variables
        env_manager = EnvironmentManager()
        env_manager.load_from_file(env_file_path)

        if args.list:
            all_entries = env_manager.get_all_entries()
            io_manager.info(f"Loaded variables from {env_file_path}:")
            for entry in all_entries:
                io_manager.print(f"  {entry.key}")
            return 0

        # 4. Setup terminal manager and run
        terminal_manager = TerminalManager(
            env_manager=env_manager,
            formatter=formatter,
            io_manager=io_manager,
            display_keys=display_keys,
            display_all=display_all,
        )

        if not args.command:
            # Show banner and exit if no command is provided
            terminal_manager.display_banner()
            return 0

        command_str = " ".join(args.command)
        return terminal_manager.run_command(command_str)

    except (ConfigError, EnvFileError, FileNotFoundError) as e:
        io_manager.error(f"Error: {e}")
        return 1
    except KeyboardInterrupt:
        io_manager.warning("\nOperation cancelled by user.")
        return 130
    except Exception as e:
        io_manager.error(f"An unexpected error occurred: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
