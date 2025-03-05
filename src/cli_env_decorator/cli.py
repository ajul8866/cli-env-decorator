"""Command-line interface for the CLI Environment Decorator."""

import argparse
import sys
from typing import Optional

try:
    from .config import Config
    from .core import EnvDecorator
    from .exceptions import ConfigError, EnvFileError
    from .interactive import InteractiveMode
    from .io import IOManager
    from .version import __version__
except ImportError:
    # Fallback for direct execution
    from cli_env_decorator.config import Config
    from cli_env_decorator.core import EnvDecorator
    from cli_env_decorator.exceptions import ConfigError, EnvFileError
    from cli_env_decorator.interactive import InteractiveMode
    from cli_env_decorator.io import IOManager
    from cli_env_decorator.version import __version__


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command line arguments.
    
    Args:
        args: Optional list of arguments to parse (defaults to sys.argv)
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog='cli-env-decorator',
        description='Display environment variables in terminal decoration',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  cli-env-decorator                    # Use default config
  cli-env-decorator --interactive      # Interactive configuration
  cli-env-decorator --env .env.prod    # Use specific env file
  cli-env-decorator --no-colors        # Disable colored output
  cli-env-decorator --config custom.toml  # Use custom config file
        """
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'cli-env-decorator {__version__}'
    )
    
    parser.add_argument(
        '--env', '-e',
        help='Path to environment file (default: .env)',
        metavar='FILE'
    )
    
    parser.add_argument(
        '--config', '-c',
        help='Path to configuration file',
        metavar='FILE'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Start interactive configuration mode'
    )
    
    parser.add_argument(
        '--no-colors',
        action='store_true',
        help='Disable colored output'
    )
    
    parser.add_argument(
        '--init',
        action='store_true',
        help='Initialize default configuration file'
    )
    
    parser.add_argument(
        '--show',
        help='Show specific environment variables (comma-separated)',
        metavar='VARS'
    )
    
    parser.add_argument(
        '--position',
        choices=['top', 'bottom', 'left', 'right'],
        help='Display position (overrides config)'
    )
    
    parser.add_argument(
        '--style',
        choices=['minimal', 'compact', 'detailed', 'colorful'],
        help='Display style (overrides config)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be displayed without applying decoration'
    )
    
    parser.add_argument(
        'command',
        nargs=argparse.REMAINDER,
        help='Command to run with decorated environment'
    )
    
    return parser.parse_args(args)


def main(args: Optional[list] = None) -> int:
    """Main entry point for the CLI application.
    
    Args:
        args: Optional list of arguments (defaults to sys.argv)
        
    Returns:
        Exit code (0 for success, non-zero for error)
    """
    try:
        parsed_args = parse_args(args)
        
        # Initialize I/O manager
        use_colors = not parsed_args.no_colors
        io = IOManager(use_colors=use_colors)
        
        # Handle init flag
        if parsed_args.init:
            config = Config(config_file=parsed_args.config)
            if config.exists():
                if not io.confirm(f"Configuration file {config.config_file} exists. Overwrite?"):
                    return 1
            config.save_defaults()
            io.success(f"Initialized configuration at {config.config_file}")
            return 0
        
        # Handle interactive mode
        if parsed_args.interactive:
            try:
                config = Config(config_file=parsed_args.config)
                if not config.exists():
                    config.load_defaults()
                
                # Override env file if specified
                if parsed_args.env:
                    config.env_file = parsed_args.env
                    
                interactive_mode = InteractiveMode(io)
                success = interactive_mode.configure_interactively(config)
                return 0 if success else 1
                
            except ConfigError as e:
                io.error(f"Configuration error: {e}")
                return 1
            except KeyboardInterrupt:
                io.warning("\nOperation cancelled by user")
                return 130
        
        # Load configuration
        try:
            config = Config(config_file=parsed_args.config)
            config.load()
        except ConfigError as e:
            io.error(f"Configuration error: {e}")
            return 1
        
        # Override config with command line arguments
        if parsed_args.env:
            config.env_file = parsed_args.env
        if parsed_args.position:
            config.position = parsed_args.position
        if parsed_args.style:
            config.style = parsed_args.style
        
        # Handle show flag
        if parsed_args.show:
            config.display_vars = [v.strip() for v in parsed_args.show.split(',') if v.strip()]
        
        # Initialize decorator
        try:
            decorator = EnvDecorator(config, io_manager=io)
        except (ConfigError, EnvFileError) as e:
            io.error(f"Initialization error: {e}")
            return 1
        
        # Handle dry run
        if parsed_args.dry_run:
            output = decorator.get_preview()
            if output:
                io.info("\nPreview of decoration output:")
                io.print(output)
            else:
                io.warning("No variables would be displayed")
            return 0
        
        # Apply decoration
        if parsed_args.command:
            # Run with decoration
            return decorator.run_with_decoration(parsed_args.command)
        else:
            # Just display decoration
            decorator.apply()
            return 0
            
    except KeyboardInterrupt:
        # Clean shutdown on Ctrl+C
        return 130
    except Exception as e:
        # Unexpected error
        try:
            io.error(f"Unexpected error: {e}")
        except Exception:
            print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def entry_point() -> None:
    """Entry point for console script."""
    sys.exit(main())


if __name__ == '__main__':
    entry_point()