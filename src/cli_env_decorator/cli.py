"""Command-line interface for the cli-env-decorator."""
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional

from .config import Config
from .core import EnvDecorator
from .loader import EnvironmentLoader
from .terminal import Terminal


class CLI:
    """Command-line interface for environment decoration."""

    def __init__(self):
        self.parser = self._create_parser()
        self.env_decorator: Optional[EnvDecorator] = None

    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the command-line argument parser."""
        parser = argparse.ArgumentParser(
            prog="cli-env-decorator",
            description="Display environment variables in terminal decoration",
        )

        parser.add_argument(
            "--env-file",
            type=Path,
            default=Path(".env"),
            help="Path to environment file (default: .env)",
        )

        parser.add_argument(
            "--config",
            type=Path,
            help="Path to configuration file (default: look in standard locations)",
        )

        parser.add_argument(
            "--variables",
            nargs="*",
            help="Specific variables to display (overrides config)",
        )

        parser.add_argument(
            "--format",
            choices=["footer", "status-bar", "minimal"],
            default="footer",
            help="Display format (default: footer)",
        )

        parser.add_argument(
            "--no-color",
            action="store_true",
            help="Disable colored output",
        )

        parser.add_argument(
            "--show-all",
            action="store_true",
            help="Show all environment variables (use with caution)",
        )

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be displayed without decorating the terminal",
        )

        parser.add_argument(
            "--output",
            choices=["print", "return"],
            default="print",
            help="Output method (default: print)",
        )

        return parser

    def run(self, args: Optional[List[str]] = None) -> None:
        """Run the CLI with the given arguments."""
        try:
            parsed_args = self.parser.parse_args(args)
            config = self._load_config(parsed_args)
            env_loader = self._create_loader(parsed_args, config)
            terminal = self._create_terminal(parsed_args, config)
            
            self.env_decorator = EnvDecorator(config, env_loader, terminal)
            
            if parsed_args.show_all:
                # Override config to show all variables
                config.display_variables = None
            elif parsed_args.variables:
                # Override config with specified variables
                config.display_variables = parsed_args.variables

            if parsed_args.dry_run:
                self._dry_run()
            else:
                self.env_decorator.decorate()

        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Unexpected error: {e}", file=sys.stderr)
            sys.exit(1)

    def _load_config(self, args: argparse.Namespace) -> Config:
        """Load configuration based on arguments."""
        config_path = args.config if args.config else None
        return Config.from_file(config_path) if config_path else Config()

    def _create_loader(self, args: argparse.Namespace, config: Config) -> EnvironmentLoader:
        """Create and configure the environment loader."""
        loader = EnvironmentLoader(args.env_file, config.delimiter)
        loader.load()
        return loader

    def _create_terminal(self, args: argparse.Namespace, config: Config) -> Terminal:
        """Create and configure the terminal."""
        format_type = getattr(config, "format_type", "footer")
        terminal = Terminal(
            format_type=format_type,
            use_colors=not args.no_color,
        )
        terminal.update_from_config(config)
        return terminal

    def _dry_run(self) -> None:
        """Perform a dry run showing what would be displayed."""
        if not self.env_decorator:
            return

        content = self.env_decorator._get_decoration_content()
        print("Dry run - would display:")
        print("-" * 40)
        print(content)
        print("-" * 40)


def main() -> None:
    """Entry point for the CLI."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
