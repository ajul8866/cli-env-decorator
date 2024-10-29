"""Command-line interface for the CLI Env Decorator."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from rich.console import Console

from .config import DecoratorConfig, ConfigManager
from .environment import EnvLoader
from .renderer import Renderer
from .interactive import InteractiveSelector
from .exceptions import ConfigurationError, EnvironmentLoadError


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command-line arguments.
    
    Args:
        args: List of arguments to parse (defaults to sys.argv[1:])
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog="cli-env-decorator",
        description="Display environment variables as terminal decorations"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=Path,
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--env-file", "-e",
        type=Path,
        help="Path to environment file (e.g., .env)"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode to select variables"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be displayed without applying"
    )
    
    parser.add_argument(
        "--no-restore",
        action="store_true",
        help="Don't restore terminal state on exit"
    )
    
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Preview the decorator without applying to terminal"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )
    
    return parser.parse_args(args)


def main(args: Optional[list] = None) -> int:
    """Main entry point for the CLI.
    
    Args:
        args: Command-line arguments (defaults to sys.argv[1:])
        
    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        parsed_args = parse_args(args)
        console = Console()
        
        # Load configuration
        config_manager = ConfigManager(parsed_args.config)
        config = config_manager.load_config()
        
        # Override config with command-line arguments
        if parsed_args.env_file:
            config.env_file = parsed_args.env_file
        config.dry_run = parsed_args.dry_run
        config.restore_terminal = not parsed_args.no_restore
        
        # Load environment variables
        env_loader = EnvLoader(config.env_file)
        
        if parsed_args.interactive:
            # Interactive mode
            selector = InteractiveSelector(env_loader, config, console)
            selected_vars = selector.run_interactive_selection()
            if not selected_vars:
                console.print("[yellow]No variables selected. Exiting.")
                return 0
            config.selected_keys = list(selected_vars.keys())
        
        # Load selected variables
        env_vars = env_loader.load(config.selected_keys)
        
        if not env_vars:
            console.print("[yellow]No environment variables to display.")
            return 0
        
        # Render the decoration
        renderer = Renderer(config, console)
        
        if parsed_args.preview:
            renderer.render_footer(env_vars, temporary=True)
            console.print("\n[green]Preview complete. Press any key to continue...")
            console.input()
        else:
            renderer.apply_decoration(env_vars)
            
            if config.dry_run:
                console.print("\n[cyan]Dry run complete - no changes applied.")
            else:
                console.print("\n[green]Environment decoration applied.")
                console.print("[dim]Press Ctrl+C to restore terminal...")
                
                try:
                    import time
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    if config.restore_terminal:
                        renderer.restore_terminal()
                        console.print("\n[yellow]Terminal restored.")
        
        return 0
        
    except ConfigurationError as e:
        Console().print(f"[red]Configuration error: {e}")
        return 1
    except EnvironmentLoadError as e:
        Console().print(f"[red]Environment loading error: {e}")
        return 1
    except Exception as e:
        Console().print(f"[red]Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
