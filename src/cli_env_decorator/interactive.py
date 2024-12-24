"""Interactive mode for cli-env-decorator."""
from __future__ import annotations

from .io import IO
from .config import Config
from .exceptions import UserCancelError, ConfigError
from .terminal import Terminal


def run_interactive_setup(existing_config: Optional[Config] = None) -> Config:
    """Run an interactive configuration setup.
    
    Args:
        existing_config: An existing Config object to use as a base.
                        If provided, its values will be used as defaults.
    
    Returns:
        A new Config object populated with user responses.
    
    Raises:
        UserCancelError: If the user chooses to cancel the setup.
    """
    terminal = Terminal()
    io = IO(terminal=terminal)

    if existing_config:
        io.display_info("Configuring cli-env-decorator (using existing config as defaults)...")
    else:
        io.display_info("Configuring cli-env-decorator...")

    # 1. Source file path
    default_source = existing_config.source_file if existing_config else ".env"
    source_file = io.prompt("Enter path to environment file", default=default_source)
    if not source_file:
        io.display_error("Source file path cannot be empty.")
        raise UserCancelError()

    # 2. Variables to display
    default_vars_str = existing_config.display_vars_str if existing_config else ""
    prompt_vars = "Enter keys to display (comma-separated)"
    if default_vars_str:
        prompt_vars += f" [{default_vars_str}]"
    display_vars_str = io.prompt(prompt_vars, default=default_vars_str)

    display_vars = []
    if display_vars_str:
        display_vars = [v.strip() for v in display_vars_str.split(",") if v.strip()]

    # 3. Separator
    default_sep = existing_config.separator if existing_config else " | "
    separator = io.prompt("Enter separator for key-value pairs", default=default_sep)
    if not separator:
        separator = " | " # Fallback

    # 4. Position
    default_pos = existing_config.position.value if existing_config else "footer"
    position_choice = io.prompt(
        "Display position [footer/header]",
        default=default_pos
    ).lower()
    try:
        from .config import Position
        position = Position(position_choice)
    except ValueError:
        io.display_warning(f"Invalid position '{position_choice}'. Defaulting to footer.")
        position = Position.FOOTER

    # 5. Create and validate the new config
    try:
        new_config = Config(
            source_file=source_file,
            display_vars=display_vars,
            separator=separator,
            position=position
        )
        # Trigger validation
        _ = new_config.display_vars_str
    except ConfigError as e:
        io.display_error(f"Configuration error: {e}")
        raise UserCancelError() from e

    io.display_success("Configuration complete.")
    return new_config

