import sys
import shutil
from typing import List, Optional

from cli_env_decorator.renderer import DisplaySegment


class TerminalInterface:
    """Handles all direct terminal interactions and display logic."""

    def __init__(self, stream=None):
        self.stream = stream or sys.stderr
        self._term_width = None

    @property
    def width(self) -> int:
        """Get the effective terminal width for rendering."""
        if self._term_width:
            return self._term_width
        
        try:
            size = shutil.get_terminal_size()
            # Fallback if size cannot be determined (e.g., redirected output)
            return size.columns if size.columns > 0 else 80
        except (OSError, AttributeError):
            return 80  # Conservative default

    def set_width(self, width: int):
        """Override the detected terminal width, for testing or forced layout."""
        if width <= 0:
            raise ValueError("Terminal width must be positive")
        self._term_width = width

    def reset_width(self):
        """Reset to auto-detected terminal width."""
        self._term_width = None

    def print_line(self, text: str, end: str = '\n'):
        """Print a line of text to the configured stream."""
        if not isinstance(text, str):
            raise TypeError("Text to print must be a string")
        
        try:
            print(text, file=self.stream, end=end)
        except (AttributeError, OSError) as e:
            # Fallback to stdout if stderr fails or is invalid
            print(text, file=sys.__stderr__, end=end)

    def render_segments(self, segments: List[DisplaySegment]) -> str:
        """Render a list of DisplaySegments into a single line string."""
        if not segments:
            return ''
        
        total_content_width = sum(seg.width for seg in segments)
        
        # Calculate total needed width (including spacing)
        spacing = 2  # Two spaces between segments
        total_needed_width = total_content_width + (spacing * (len(segments) - 1))
        
        # Build the output string
        output_parts = []
        for i, seg in enumerate(segments):
            output_parts.append(seg.content)
            if i < len(segments) - 1:
                output_parts.append(' ' * spacing)
        
        rendered_line = ''.join(output_parts)
        
        # Truncate if line is too long
        if len(rendered_line) > self.width:
            # Keep as much of the beginning as possible, add '...'
            trunc_marker = '...'
            max_len = self.width - len(trunc_marker)
            rendered_line = rendered_line[:max_len] + trunc_marker
            
        return rendered_line

    def display(self, segments: List[DisplaySegment], prefix: str = ''):
        """Display the given segments on the terminal."""
        rendered_line = self.render_segments(segments)
        if rendered_line:
            self.print_line(prefix + rendered_line, end='\n')
