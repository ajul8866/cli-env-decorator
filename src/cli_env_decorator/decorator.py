from __future__ import annotations

import logging
from typing import TextIO

from cli_env_decorator.core import Core
from cli_env_decorator.models import Config
from cli_env_decorator.renderer import Renderer

logger = logging.getLogger(__name__)


class Decorator:
    """Main class to orchestrate the loading and display of environment variables.

    The Decorator is responsible for:
    1. Loading configuration and environment variables.
    2. Determining what should be displayed.
    3. Delegating the rendering task to the Renderer class.

    This class acts as the high-level controller, keeping rendering concerns
    separate in the Renderer module.
    """

    def __init__(self, config: Config, output_stream: TextIO):
        """Initializes the Decorator.

        Args:
            config: The application configuration.
            output_stream: The stream to write the output to (e.g., sys.stdout).
        """
        self._config = config
        self._output_stream = output_stream
        self._core = Core(config)
        self._renderer = Renderer(config, output_stream)

    def display(self) -> None:
        """Fetches and displays the configured environment variables.

        This is the main method to trigger the decoration process.
        It uses the Core to get the data and the Renderer to display it.
        """
        logger.debug("Displaying environment variables using the Decorator.")
        try:
            env_vars = self._core.get_env_vars_to_display()
            self._renderer.render(env_vars)
        except Exception:
            # The Renderer class now handles its own fallback rendering on error.
            # This except block prevents the exception from bubbling up
            # and disrupting the application that is calling display().
            logger.exception("An error occurred in the display process.")
