"""Terminal decorator for displaying environment variables."""

import os
import sys
from typing import Dict, List, Optional

from .config import Config
from .environment import EnvironmentManager
from .renderer import TerminalRenderer


class EnvironmentDecorator:
    """Decorates terminal output with environment variable information."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize the decorator with optional config path.

        Args:
            config_path: Path to configuration file
        """
        self.config = Config(config_path)
        self.env_manager = EnvironmentManager(self.config.env_file)
        self.renderer = TerminalRenderer()
        self._displayed_vars: List[str] = []

    def load_environment(self, env_file: Optional[str] = None) -> Dict[str, str]:
        """Load environment variables from file.

        Args:
            env_file: Optional path to environment file

        Returns:
            Dictionary of loaded environment variables
        """
        if env_file:
            self.env_manager = EnvironmentManager(env_file)
        
        return self.env_manager.load()

    def display_variables(self, vars_to_display: Optional[List[str]] = None) -> None:
        """Display selected environment variables in terminal footer.

        Args:
            vars_to_display: List of variable names to display
        """
        env_vars = self.env_manager.get_all()
        
        # Filter variables if specified
        if vars_to_display:
            env_vars = {k: v for k, v in env_vars.items() if k in vars_to_display}
        elif self.config.display_vars:
            env_vars = {k: v for k, v in env_vars.items() if k in self.config.display_vars}
        
        # Render and display
        rendered = self.renderer.render_vars(env_vars, self.config.group)
        footer = self.renderer.format_footer(rendered)
        
        if footer:
            print("\n" + footer, file=sys.stderr)
            self._displayed_vars = [k for k, _ in rendered]

    @property
    def displayed_variables(self) -> List[str]:
        """Get list of variables currently displayed."""
        return self._displayed_vars.copy()

    def clear_display(self) -> None:
        """Clear the displayed variables."""
        if self._displayed_vars:
            print("\033[F\033[K" * len(self._displayed_vars), end="", file=sys.stderr)
            self._displayed_vars.clear()
