from __future__ import annotations

from cli_env_decorator.models import Config
from cli_env_decorator.renderer import Renderer


def display_banner(config: Config) -> None:
    """Legacy function to display environment variables as a banner.

    .. deprecated:: 0.2.0
       Use the :class:`Renderer` class directly for more control.
    """
    # This function is maintained for backwards compatibility.
    # It uses the new Renderer to maintain the same behavior.
    # The main rendering logic has been moved to the Renderer class.

    import sys

    renderer = Renderer(config, sys.stdout)
    # Forcing banner mode regardless of config for this legacy function
    config.banner.enabled = True
    config.footer.enabled = False

    env_vars_to_show = []
    for var in config.env_vars:
        env_vars_to_show.extend(config.loader.load(var))
    renderer.render(env_vars_to_show)
