from .config import ConfigManager
from .loader import EnvironmentLoader
from .terminal import TerminalDecorator


def run(env_file: str, config_file: str, env_prefix: str = ''):
    """Runs the CLI environment decorator.

    Args:
        env_file: Path to the environment file (e.g., .env).
        config_file: Path to the configuration file.
        env_prefix: Optional prefix for variables to fetch.
    """
    try:
        # Load configuration
        config_manager = ConfigManager()
        config = config_manager.load_config(config_file)

        # Load environment variables
        loader = EnvironmentLoader()
        # Pass env_prefix to loader if it supports it
        env_vars = loader.load_from_file(env_file)
        
        # Filter variables if a prefix is provided (simple key filtering)
        if env_prefix:
            env_vars = {k: v for k, v in env_vars.items() if k.startswith(env_prefix)}

        # Generate and print the terminal decoration
        decorator = TerminalDecorator()
        decoration = decorator.generate_decoration(
            env_vars=env_vars,
            hidden_vars=config.hidden_vars,
            group_prefixes=config.group_prefixes,
            border_char=config.border_char,
            align=config.align,
        )
        decorator.print_decoration()

    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
