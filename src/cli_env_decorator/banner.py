"""
Manages the display banner for environment variables.
"""

from typing import List, Optional, Any, Dict

from .renderer import Renderer
from .io import IO
from .models import DisplayItem
from .exceptions import CliEnvDecoratorError


class Banner:
    """
    Manages the display of environment information in the terminal.
    """

    def __init__(self, renderer: Optional[Renderer] = None, io: Optional[IO] = None):
        """
        Initialize the Banner.

        Args:
            renderer: Optional renderer instance. If None, a default renderer is created.
            io: Optional IO instance. If None, a default IO is created.
        """
        self.renderer = renderer or Renderer()
        self.io = io or IO()

    def show(self, items: List[DisplayItem], mode: str = "footer", title: Optional[str] = None) -> None:
        """
        Display environment information in the terminal.

        Args:
            items: List of display items.
            mode: Display mode ("footer" or "banner").
            title: Optional title for the display.

        Raises:
            CliEnvDecoratorError: If display mode is invalid.
        """
        if mode not in ["footer", "banner"]:
            raise CliEnvDecoratorError(f"Invalid display mode: {mode}. Must be 'footer' or 'banner'.")

        if mode == "footer":
            self._show_footer(items, title)
        else:
            self._show_banner(items, title)

    def _show_footer(self, items: List[DisplayItem], title: Optional[str] = None) -> None:
        """
        Display environment information as a footer.

        Args:
            items: List of display items.
            title: Optional title for the display.
        """
        if not items:
            return

        self._save_cursor()
        self._clear_line()
        self.io.write(self.renderer.render(items, title))
        self._restore_cursor()

    def _show_banner(self, items: List[DisplayItem], title: Optional[str] = None) -> None:
        """
        Display environment information as a banner.

        Args:
            items: List of display items.
            title: Optional title for the display.
        """
        if not items:
            return

        self.io.write(self.renderer.render(items, title))

    def _save_cursor(self) -> None:
        """
        Save cursor position.
        """
        self.io.write("\\033[s")

    def _restore_cursor(self) -> None:
        """
        Restore cursor position.
        """
        self.io.write("\\033[u")

    def _clear_line(self) -> None:
        """
        Clear the current line.
        """
        self.io.write("\\033[2K")
        self.io.write("\\033[G")
