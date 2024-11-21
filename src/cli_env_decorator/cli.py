"""Command-line interface for cli-env-decorator."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .config import Config
from .core import DecoratorCore
from .exceptions import ConfigurationError, EnvironmentFileError
from .loader import EnvironmentLoader


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables in your terminal.",
    )
    parser.add_argument(
        "--env-file",
        type=str,
        default=".env",
        help="Path to environment file (default: .env)",
    )
    parser.add_argument(
        "--config-file",
        type=str,
        default=".env-decorator.json",
        help="Path to configuration file (default: .env-decorator.json)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be displayed without modifying the terminal",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Enter interactive mode to select variables",
    )
    return parser.parse_args(args)


def main() -> int:
    """Main entry point for the CLI."""
    try:
        args = parse_args()

        # Load configuration
        try:
            config = Config.from_file(args.config_file)
        except ConfigurationError as e:
            print(f"Error loading configuration: {e}", file=sys.stderr)
            return 1

        # Load environment
        try:
            env_loader = EnvironmentLoader(args.env_file)
            env_vars = env_loader.load()
        except EnvironmentFileError as e:
            print(f"Error loading environment file: {e}", file=sys.stderr)
            return 1

        # Initialize core
        core = DecoratorCore(config=config, env_vars=env_vars)

        if args.interactive:
            from .interactive import InteractiveMode

            interactive = InteractiveMode(core)
            selected_vars = interactive.run()
            if selected_vars:
                core.set_selected_vars(selected_vars)
            else:
                print("No variables selected.", file=sys.stderr)
                return 0

        # Apply decorator
        if args.dry_run:
            output = core.render_decoration()
            print(output)
        else:
            core.apply_decoration()

        return 0

    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
