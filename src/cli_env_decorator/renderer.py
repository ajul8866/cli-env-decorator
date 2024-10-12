"""Footer rendering component for the CLI Environment Decorator."""

from __future__ import annotations

from typing import List, Dict, Any

from .config import Config
from .terminal import TerminalManager


class FooterRenderer:
    """Renders environment information as a footer in the terminal."""

    def __init__(self, config: Config, terminal: TerminalManager):
        """Initialize the footer renderer.
        
        Args:
            config: The application configuration.
            terminal: The terminal manager instance.
        """
        self.config = config
        self.terminal = terminal

    def _build_line(self, key: str, value: Any) -> str:
        """Build a single line for the footer.
        
        Args:
            key: The environment variable key.
            value: The environment variable value.
            
        Returns:
            A formatted string for a single footer line.
        """
        # Truncate value if too long to prevent wrapping
        max_val_len = self.terminal.get_terminal_width() // 3
        value_str = str(value)
        if len(value_str) > max_val_len:
            value_str = value_str[:max_val_len - 3] + '...'
            
        return f"  {self.config.format.key_color}{key}{self.config.format.reset}: {self.config.format.value_color}{value_str}{self.config.format.reset}"

    def render(self, env_vars: Dict[str, Any]) -> List[str]:
        """Render the footer content as a list of strings.
        
        Args:
            env_vars: Dictionary of environment variables to display.
            
        Returns:
            A list of strings, where each string is a line of the footer.
        """
        lines: List[str] = []
        
        # Process grouped and non-grouped variables separately for clarity
        grouped_vars = {}
        ungrouped_vars = {}
        
        for key in self.config.display.order:
            if key not in env_vars:
                continue
                
            if self.config.display.seperator in key:
                group_name, var_name = key.split(self.config.display.seperator, 1)
                if group_name not in grouped_vars:
                    grouped_vars[group_name] = {}
                grouped_vars[group_name][var_name] = env_vars[key]
            else:
                ungrouped_vars[key] = env_vars[key]

        # Render ungrouped variables
        for key, value in ungrouped_vars.items():
            lines.append(self._build_line(key, value))
            
        # Render grouped variables
        for group_name, group_vars in grouped_vars.items():
            # Add group header if there are ungrouped vars or other groups
            if ungrouped_vars or lines:
                lines.append("")  # Add blank line before group
                
            lines.append(f"  {self.config.format.group_color}{group_name}{self.config.format.reset}:")
            for var_name, value in group_vars.items():
                lines.append(f"    {self.config.format.key_color}{var_name}{self.config.format.reset}: {self.config.format.value_color}{value}{self.config.format.reset}")

        return lines

    def display(self, env_vars: Dict[str, Any]) -> None:
        """Display the footer in the terminal.
        
        Args:
            env_vars: Dictionary of environment variables to display.
        """
        if not env_vars:
            return

        lines = self.render(env_vars)
        if not lines:
            return
            
        # Build the final footer string with borders
        term_width = self.terminal.get_terminal_width()
        
        # Top border
        border = f"{self.config.format.border_color}{self.config.format.border_char * term_width}{self.config.format.reset}"
        footer_lines = [border]
        
        # Content lines with padding
        for line in lines:
            # Ensure line doesn't exceed terminal width
            if len(line) < term_width:
                footer_lines.append(line + ' ' * (term_width - len(line)))
            else:
                footer_lines.append(line[:term_width])
                
        # Bottom border
        footer_lines.append(border)
        
        # Print the entire footer block
        self.terminal.print_footer("\n".join(footer_lines))
