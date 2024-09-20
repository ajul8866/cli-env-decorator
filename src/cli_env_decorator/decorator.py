from typing import List, Optional, Dict, Any

from cli_env_decorator.config import DecoratorConfig, DisplayItem
from cli_env_decorator.environment import EnvironmentProvider
from cli_env_decorator.renderer import Renderer, DisplaySegment
from cli_env_decorator.terminal import TerminalInterface
from cli_env_decorator.exceptions import ConfigurationError


class EnvironmentDecorator:
    """Coordinates decoration of the terminal with environment information."""

    def __init__(self, config: DecoratorConfig, env_provider: EnvironmentProvider,
                 terminal: Optional[TerminalInterface] = None):
        self.config = config
        self.env_provider = env_provider
        self.terminal = terminal or TerminalInterface()
        self.renderer = Renderer()

    def _prepare_data(self) -> Dict[str, str]:
        """Prepare and validate data for rendering."""
        if not self.config.items:
            raise ConfigurationError("No display items configured")

        # Fetch all required values from the environment
        prepared_data = {}
        for item in self.config.items:
            try:
                value = self.env_provider.get(item.key)
                if value is None:
                    raise ConfigurationError(f"Environment variable '{item.key}' not found or is null")
                prepared_data[item.display_key or item.key] = value
            except Exception as e:
                raise ConfigurationError(f"Failed to fetch value for key '{item.key}': {e}")
        
        return prepared_data

    def _render(self, data: Dict[str, str]) -> List[DisplaySegment]:
        """Render the data into display segments."""
        try:
            # Use the configured format string if available
            if self.config.format_string:
                return self.renderer.render_from_template(self.config.format_string, data)
            # Otherwise, render the configured items
            return self.renderer.render_items(self.config.items, data)
        except Exception as e:
            raise ConfigurationError(f"Failed to render display: {e}")

    def display(self) -> None:
        """Fetch, render, and display the environment decoration."""
        try:
            data = self._prepare_data()
            segments = self._render(data)
            self.terminal.display(segments, prefix=self.config.prefix)
        except ConfigurationError as e:
            # Config errors are user errors, print to stderr without decoration
            print(f"cli-env-decorator error: {e}", file=self.terminal.stream)
        except Exception as e:
            # Unexpected errors
            print(f"cli-env-decorator: An unexpected error occurred: {e}", file=self.terminal.stream)
