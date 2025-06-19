"""Terminal renderer for displaying environment information."""

import sys
from typing import List, Dict, Any, TextIO

from cli_env_decorator.formatter import BaseFormatter
from cli_env_decorator.exceptions import RenderError


class TerminalRenderer:
    """Renders formatted environment information to the terminal."""

    def __init__(self, formatter: BaseFormatter, stream: TextIO = sys.stderr):
        """Initialize the renderer with a specific formatter."""
        self.formatter = formatter
        self.stream = stream

    def render(self, env_data: Dict[str, Any]) -> None:
        """Render the provided environment data to the terminal.
        
        Args:
            env_data: Dictionary containing environment variables to display.
            
        Raises:
            RenderError: If rendering fails for any reason.
        """
        if not env_data:
            # Nothing to display, exit silently
            return

        try:
            filtered_data = self._filter_empty_values(env_data)
            if not filtered_data:
                # All values were empty, nothing to render
                return

            formatted_output = self.formatter.format(filtered_data)
            self._write_to_stream(formatted_output)
        except Exception as e:
            # Catch any exception during rendering and wrap it
            raise RenderError(f"Failed to render environment data: {e}") from e

    def _filter_empty_values(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Filter out entries with empty values from the data dictionary.
        
        Args:
            data: The original dictionary of environment variables.
            
        Returns:
            A new dictionary containing only entries with non-empty values.
        """
        return {key: value for key, value in data.items() if value is not None and value != ""}

    def _write_to_stream(self, output: str) -> None:
        """Write the formatted output to the configured stream.
        
        This method handles potential IOErrors during writing.
        
        Args:
            output: The formatted string to write.
            
        Raises:
            RenderError: If the stream is closed or not writable.
        """
        try:
            self.stream.write(output)
            self.stream.flush()
        except (IOError, ValueError) as e:
            # ValueError can be raised if stream is closed
            raise RenderError(f"Failed to write to output stream: {e}") from e


class VoidRenderer:
    """A renderer that does nothing. Used for testing or disabling output."""

    def __init__(self, formatter: BaseFormatter | None = None):
        # Formatter is not used but kept for interface compatibility
        self.formatter = formatter

    def render(self, env_data: Dict[str, Any]) -> None:
        """Render method that does nothing."""
        pass
