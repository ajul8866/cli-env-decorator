"""Banner display functionality for CLI environment decorator."""

from typing import Optional, List
from .terminal import EscapeSequences, format_text, get_terminal_info, TTYDetector
from .models import DisplayConfig, EnvironmentVariable
from .io import get_terminal_width


class BannerRenderer:
    """Renders environment information as a terminal banner."""

    def __init__(self, config: DisplayConfig):
        self.config = config
        self.term_info = get_terminal_info()

    def _get_label(self, env_var: EnvironmentVariable) -> str:
        """Get the formatted label for an environment variable."""
        label = env_var.display_name or env_var.key.split(':')[-1]
        if self.config.style.label_format:
            label = self.config.style.label_format.format(label=label)
        return label

    def _get_value(self, env_var: EnvironmentVariable) -> str:
        """Get the formatted value for an environment variable."""
        value = env_var.value
        if not value:
            return ''

        if env_var.is_secret:
            value = '*' * min(len(value), 8)

        if self.config.style.value_format:
            value = self.config.style.value_format.format(value=value)

        return value

    def _format_pair(self, label: str, value: str) -> str:
        """Format a key-value pair with colors and styling."""
        if not value:
            return label

        # Apply colors if supported
        if self.term_info.supports_color:
            label = format_text(
                label,
                self.config.style.label_color,
                self.config.style.label_style
            )
            value = format_text(
                value,
                self.config.style.value_color,
                self.config.style.value_style
            )

        return f"{label}: {value}"

    def _render_line(self, env_vars: List[EnvironmentVariable]) -> str:
        """Render a single line of environment variables."""
        pairs = []
        for env_var in env_vars:
            label = self._get_label(env_var)
            value = self._get_value(env_var)
            pairs.append(self._format_pair(label, value))

        separator = self.config.style.separator or ' | '
        return separator.join(pairs)

    def _create_border(self, width: int, char: str = '-') -> str:
        """Create a border line."""
        return char * width

    def render(self, env_vars: List[EnvironmentVariable]) -> Optional[str]:
        """Render the complete banner."""
        if not env_vars:
            return None

        # Group variables by line
        lines = []
        current_line = []
        current_length = 0

        for var in env_vars:
            label = self._get_label(var)
            value = self._get_value(var)
            pair_text = f"{label}: {value}" if value else label
            pair_length = len(pair_text)

            if current_line:
                # Add separator length
                pair_length += len(self.config.style.separator or ' | ')

            if current_length + pair_length > self.config.style.max_line_width and current_line:
                lines.append(current_line)
                current_line = [var]
                current_length = len(pair_text)
            else:
                current_line.append(var)
                current_length += pair_length

        if current_line:
            lines.append(current_line)

        # Render the banner
        rendered_lines = []

        # Add top border if enabled
        if self.config.style.border_top:
            border_char = self.config.style.border_char or '-'
            rendered_lines.append(
                self._create_border(
                    self.config.style.max_line_width,
                    border_char
                )
            )

        # Add each line of variables
        for line_vars in lines:
            line_text = self._render_line(line_vars)
            if self.config.style.padding:
                padding = self.config.style.padding_width or 1
                line_text = ' ' * padding + line_text + ' ' * padding
            rendered_lines.append(line_text)

        # Add bottom border if enabled
        if self.config.style.border_bottom:
            border_char = self.config.style.border_char or '-'
            rendered_lines.append(
                self._create_border(
                    self.config.style.max_line_width,
                    border_char
                )
            )

        return '\n' + '\n'.join(rendered_lines)


class BannerDisplay:
    """Handles displaying and clearing banners in the terminal."""

    def __init__(self, config: DisplayConfig):
        self.config = config
        self.renderer = BannerRenderer(config)
        self._current_lines = 0

    def show(self, env_vars: List[EnvironmentVariable]) -> str:
        """Display the banner and return the displayed content."""
        if not TTYDetector.is_safe_for_ansi():
            return ''

        banner = self.renderer.render(env_vars)
        if not banner:
            return ''

        # Move cursor down if we're not at the bottom
        if self.config.style.position == 'bottom':
            # Save cursor position
            print(EscapeSequences.CURSOR_SAVE, end='', flush=True)

            # Move to bottom of terminal
            term_height = get_terminal_width()
            # Move down to bottom - banner height
            lines = banner.count('\n') + 1
            for _ in range(term_height - lines):
                print(EscapeSequences.CURSOR_DOWN.format(n=1), end='', flush=True)

        print(banner, flush=True)
        self._current_lines = banner.count('\n') + 1

        # Restore cursor if we moved it
        if self.config.style.position == 'bottom':
            print(EscapeSequences.CURSOR_RESTORE, end='', flush=True)

        return banner

    def clear(self):
        """Clear the displayed banner."""
        if not TTYDetector.is_safe_for_ansi() or self._current_lines == 0:
            return

        if self.config.style.position == 'bottom':
            # Save cursor
            print(EscapeSequences.CURSOR_SAVE, end='', flush=True)

            # Move to bottom
            term_height = get_terminal_width()
            for _ in range(term_height - self._current_lines):
                print(EscapeSequences.CURSOR_DOWN.format(n=1), end='', flush=True)

        # Clear lines
        for _ in range(self._current_lines):
            print(EscapeSequences.CURSOR_UP.format(n=1), end='', flush=True)
            print(EscapeSequences.CLEAR_LINE, end='', flush=True)

        if self.config.style.position == 'bottom':
            # Restore cursor
            print(EscapeSequences.CURSOR_RESTORE, end='', flush=True)

        self._current_lines = 0

    def update(self, env_vars: List[EnvironmentVariable]) -> str:
        """Update the displayed banner with new environment variables."""
        self.clear()
        return self.show(env_vars)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.clear()
