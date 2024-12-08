"""CLI entrypoint for the cli-env-decorator tool."""
import argparse
import sys
from pathlib import Path
from typing import List, Optional

from cli_env_decorator import __version__
from cli_env_decorator.config import Config
from cli_env_decorator.core import EnvDecorator
from cli_env_decorator.exceptions import ConfigError, DecoratorError, FileError


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables from a file in a terminal footer.",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show version number and exit.",
    )
    # Changed from positional to named argument for clarity
    parser.add_argument(
        "--source",
        type=Path,
        default=Path(".env"),
        metavar="FILE",
        help="Path to the environment file (default: .env)",
    )
    parser.add_argument(
        "-c",
        "--config",
        type=Path,
        default=Path(".env-decorator.toml"),
        metavar="FILE",
        help="Path to the configuration file (default: .env-decorator.toml)",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode to select keys to display.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be displayed without applying the decorator.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Run the main CLI logic."""
    args = parse_args(argv)

    try:
        # Load configuration with override for the source file path
        config = Config.from_file(args.config, source_file=args.source)
        
        if args.interactive:
            from cli_env_decorator.interactive import select_keys_interactively
            selected_keys = select_keys_interactively(config.variables_to_display)
            config.variables_to_display = selected_keys

        decorator = EnvDecorator(config)
        
        if args.dry_run:
            print("Dry run - would display:")
            for line in decorator._get_formatted_lines():
                print(line)
            return 0
        else:
            decorator.apply()
            return 0

    except (ConfigError, FileError, DecoratorError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
