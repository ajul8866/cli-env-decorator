"""Environment variable renderer for terminal display."""

from typing import Dict, List, Tuple


class TerminalRenderer:
    """Handles rendering of environment variables to the terminal."""

    def __init__(self, width: int = 80):
        """Initialize the renderer with terminal width.

        Args:
            width: Terminal width in characters
        """
        self.width = width

    def render_vars(self, env_vars: Dict[str, str], group: str = None) -> List[Tuple[str, str]]:
        """Render environment variables for display.

        Args:
            env_vars: Dictionary of environment variables
            group: Optional group filter for variables

        Returns:
            List of tuples containing (key, display_value)
        """
        rendered_vars = []
        
        if group:
            # Filter variables by group prefix
            prefix = f"{group}:"
            for key, value in env_vars.items():
                if key.startswith(prefix):
                    clean_key = key[len(prefix):]
                    masked_value = self._mask_sensitive_value(value)
                    rendered_vars.append((clean_key, masked_value))
        else:
            # Render all variables
            for key, value in env_vars.items():
                masked_value = self._mask_sensitive_value(value)
                rendered_vars.append((key, masked_value))

        return rendered_vars

    def _mask_sensitive_value(self, value: str) -> str:
        """Mask sensitive environment values for display.

        Args:
            value: The value to potentially mask

        Returns:
            Masked value if sensitive, original value otherwise
        """
        sensitive_keys = ['password', 'secret', 'key', 'token']
        lower_value = value.lower()
        
        if any(sensitive in lower_value for sensitive in sensitive_keys):
            # Show first and last characters, mask the middle
            if len(value) <= 8:
                return '*' * len(value)
            return f"{value[:2]}{'*' * (len(value) - 4)}{value[-2:]}"
        
        return value

    def format_footer(self, vars_list: List[Tuple[str, str]]) -> str:
        """Format variables into a footer string.

        Args:
            vars_list: List of (key, value) tuples to display

        Returns:
            Formatted footer string
        """
        if not vars_list:
            return ""

        # Calculate padding for alignment
        max_key_len = max(len(key) for key, _ in vars_list)
        lines = []
        current_line = ""
        
        for key, value in vars_list:
            # Format the key-value pair
            padded_key = key.ljust(max_key_len)
            kv_pair = f"{padded_key}: {value}"
            
            # Check if it fits on current line
            if not current_line:
                current_line = kv_pair
            elif len(current_line) + 3 + len(kv_pair) <= self.width:
                current_line += f" | {kv_pair}"
            else:
                lines.append(current_line)
                current_line = kv_pair
        
        if current_line:
            lines.append(current_line)

        # Join lines with newlines
        return "\n".join(lines)
