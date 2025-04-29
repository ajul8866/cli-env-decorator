"""Command-line interface for the CLI environment decorator."""

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from .banner import Banner
from .config import ConfigManager
from .core import EnvDecorator
from .exceptions import ConfigError, EnvDecoratorError
from .interactive import InteractiveEditor
from .io import IOManager
from .loader import EnvLoader
from .renderer import Renderer
from .terminal import TerminalManager


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables in terminal decoration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "--env-file",
        type=str,
        default=".env",
        help="Path to environment file (default: .env)",
    )
    
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to configuration file",
    )
    
    parser.add_argument(
        "--variables",
        type=str,
        nargs="*",
        help="Specific variables to display",
    )
    
    parser.add_argument(
        "--group",
        type=str,
        action="append",
        help="Display variables from specific groups",
    )
    
    parser.add_argument(
        "--format",
        type=str,
        choices=["plain", "json", "table"],
        default="plain",
        help="Output format (default: plain)",
    )
    
    parser.add_argument(
        "--position",
        type=str,
        choices=["top", "bottom", "left", "right"],
        default="bottom",
        help="Position of decoration (default: bottom)",
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start interactive configuration mode",
    )
    
    parser.add_argument(
        "--list-vars",
        action="store_true",
        help="List all available environment variables",
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )
    
    return parser


def list_variables(loader: EnvLoader, env_file: Path, io: IOManager) -> None:
    """List all available environment variables."""
    try:
        env_data = loader.load_file(env_file)
        if not env_data:
            io.print_warning(f"No variables found in {env_file}")
            return
        
        io.print_info(f"\nVariables in {env_file}:")
        for key, value in sorted(env_data.items()):
            # Mask sensitive values
            if any(keyword in key.lower() for keyword in ['password', 'secret', 'token', 'key']):
                value = '*' * min(len(value), 8)
            io.print_info(f"  {key}: {value}")
    
    except Exception as e:
        io.print_error(f"Failed to load variables: {e}")


def run_interactive_mode(config_manager: ConfigManager, io: IOManager) -> None:
    """Run interactive configuration mode."""
    try:
        editor = InteractiveEditor(config_manager)
        config = editor.run_interactive_config()
        io.print_success("Configuration completed successfully")
    except KeyboardInterrupt:
        io.print_info("\nConfiguration cancelled by user")
    except Exception as e:
        io.print_error(f"Configuration failed: {e}")


def main(args: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    parser = create_parser()
    parsed_args = parser.parse_args(args)
    
    io = IOManager()
    
    try:
        # Initialize configuration manager
        config_path = Path(parsed_args.config) if parsed_args.config else None
        config_manager = ConfigManager(config_path)
        
        # Load configuration
        try:
            config = config_manager.load_config()
        except ConfigError as e:
            io.print_error(f"Configuration error: {e}")
            return 1
        
        # Override config with command-line arguments
        if parsed_args.env_file != ".env":
            config['env_file'] = parsed_args.env_file
        
        if parsed_args.no_color:
            config['no_color'] = True
        
        if parsed_args.format != "plain":
            config['format'] = {'type': parsed_args.format}
        
        if parsed_args.position != "bottom":
            config['position'] = parsed_args.position
        
        # Handle list variables command
        if parsed_args.list_vars:
            loader = EnvLoader()
            env_file = Path(config.get('env_file', '.env'))
            list_variables(loader, env_file, io)
            return 0
        
        # Handle interactive mode
        if parsed_args.interactive:
            run_interactive_mode(config_manager, io)
            return 0
        
        # Initialize components
        loader = EnvLoader()
        terminal = TerminalManager()
        renderer = Renderer()
        banner = Banner()
        
        # Load environment variables
        env_file = Path(config.get('env_file', '.env'))
        if not env_file.exists():
            io.print_warning(f"Environment file not found: {env_file}")
        
        env_data = loader.load_file(env_file)
        
        # Filter variables
        display_vars = parsed_args.variables or config.get('display', [])
        if display_vars:
            filtered_env = {k: v for k, v in env_data.items() if k in display_vars}
        else:
            filtered_env = env_data
        
        # Apply group filtering
        if parsed_args.group:
            groups = config.get('groups', {})
            for group in parsed_args.group:
                if group in groups:
                    patterns = groups[group]
                    for pattern in patterns:
                        for key, value in env_data.items():
                            if pattern.replace('*', '') in key:
                                filtered_env[key] = value
        
        # Initialize decorator
        decorator = EnvDecorator(
            config=config,
            terminal=terminal,
            renderer=renderer,
            banner=banner,
        )
        
        # Display environment variables
        decorator.display(filtered_env)
        
        return 0
    
    except KeyboardInterrupt:
        io.print_info("\nOperation cancelled by user")
        return 1
    
    except EnvDecoratorError as e:
        io.print_error(f"Error: {e}")
        return 1
    
    except Exception as e:
        io.print_error(f"Unexpected error: {e}")
        if not config.get('debug', False):
            io.print_info("Run with --debug for more information")
        return 1


if __name__ == "__main__":
    sys.exit(main())
