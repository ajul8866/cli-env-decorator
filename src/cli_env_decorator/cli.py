"""Command-line interface for cli-env-decorator."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .config import load_config
from .core import run_decorator
from .exceptions import ConfigError, DecoratorError, EnvFileError


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser.

    Returns:
        Configured argument parser
    """
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="A CLI tool to fetch and display environment secrets in terminal decoration.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  cli-env-decorator --env-file .env
  cli-env-decorator --env-file .env --variables API_KEY,DB_URL
  cli-env-decorator --config-file config.json
  cli-env-decorator --format-string "[{key}]={value}" --position header
        """
    )

    parser.add_argument(
        "--version",
        action="version",
        version=__version__
    )

    parser.add_argument(
        "--env-file",
        type=str,
        help="Path to the environment file (.env)"
    )

    parser.add_argument(
        "--config-file",
        type=str,
        help="Path to the configuration file (JSON or YAML)"
    )

    parser.add_argument(
        "--variables",
        nargs="+",
        help="List of variable names to display (space-separated)"
    )

    parser.add_argument(
        "--format-string",
        type=str,
        help="Format string for variable display (e.g., '{key}: {value}')"
    )

    parser.add_argument(
        "--position",
        choices=["header", "footer"],
        help="Position where to display the variables (header or footer)"
    )

    parser.add_argument(
        "--grouping",
        action="store_true",
        default=None,
        help="Enable .NET-style grouping (ConnectionStrings:Default)"
    )

    parser.add_argument(
        "--no-grouping",
        action="store_true",
        default=None,
        help="Disable .NET-style grouping"
    )

    parser.add_argument(
        "--hide-on-empty",
        action="store_true",
        default=None,
        help="Hide display if no variables are found"
    )

    parser.add_argument(
        "--no-hide-on-empty",
        action="store_true",
        default=None,
        help="Show empty display if no variables are found"
    )

    parser.add_argument(
        "--padding",
        type=int,
        help="Padding around the display"
    )

    parser.add_argument(
        "--delimiter",
        type=str,
        help="Delimiter between variables"
    )

    parser.add_argument(
        "--alignment",
        choices=["left", "center", "right"],
        help="Text alignment (left, center, or right)"
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code (0 for success, 1 for error)
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    try:
        # Handle mutually exclusive grouping options
        grouping_enabled = None
        if args.grouping:
            grouping_enabled = True
        elif args.no_grouping:
            grouping_enabled = False

        # Handle mutually exclusive hide_on_empty options
        hide_on_empty = None
        if args.hide_on_empty:
            hide_on_empty = True
        elif args.no_hide_on_empty:
            hide_on_empty = False

        config = load_config(
            config_file=args.config_file,
            env_file=args.env_file,
            variables=args.variables,
            format_string=args.format_string,
            position=args.position,
            grouping_enabled=grouping_enabled,
            hide_on_empty=hide_on_empty,
            padding=args.padding,
            delimiter=args.delimiter,
            alignment=args.alignment,
        )

        run_decorator(config)
        return 0

    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1
    except EnvFileError as e:
        print(f"Environment file error: {e}", file=sys.stderr)
        return 1
    except DecoratorError as e:
        print(f"Decorator error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
