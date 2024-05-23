import shutil
from typing import Dict, List, Optional


class TerminalDecorator:
    """Manages displaying environment variables as a terminal decoration."""

    def __init__(self, max_width: Optional[int] = None):
        self.terminal_width = max_width or shutil.get_terminal_size().columns
        self._current_decoration: Optional[str] = None

    def _build_line(self, content: str, fill_char: str = ' ', align: str = 'left') -> str:
        """Builds a single line of the decoration."""
        if len(content) > self.terminal_width:
            content = content[: self.terminal_width - 3] + '...'
        
        padding_length = self.terminal_width - len(content)
        
        if align == 'center':
            left_pad = padding_length // 2
            right_pad = padding_length - left_pad
            return fill_char * left_pad + content + fill_char * right_pad
        elif align == 'right':
            return fill_char * padding_length + content
        else: # left
            return content + fill_char * padding_length

    def _format_variables(self, env_vars: Dict[str, str], hidden_vars: List[str], group_prefixes: List[str]) -> str:
        """Formats the environment variables for display."""
        lines = []
        
        visible_vars = {k: v for k, v in env_vars.items() if k not in hidden_vars}
        
        # Group variables if prefixes are specified
        if group_prefixes:
            grouped_vars = {}
            ungrouped_vars = {}
            for key, value in visible_vars.items():
                found_group = False
                for prefix in group_prefixes:
                    if key.startswith(prefix):
                        grouped_vars.setdefault(prefix, {})[key[len(prefix):]] = value
                        found_group = True
                        break
                if not found_group:
                    ungrouped_vars[key] = value
            
            for prefix, group in grouped_vars.items():
                if group:
                    # Sort by key within the group
                    sorted_group = sorted(group.items())
                    group_line = f" {prefix}: "
                    group_line += " | ".join([f"{k}={v}" for k, v in sorted_group])
                    lines.append(group_line)
            
            if ungrouped_vars:
                # Sort ungrouped variables
                sorted_ungrouped = sorted(ungrouped_vars.items())
                line = " " + " | ".join([f"{k}={v}" for k, v in sorted_ungrouped])
                lines.append(line)
        else:
            # Simple ungrouped display
            sorted_vars = sorted(visible_vars.items())
            if sorted_vars:
                line = " " + " | ".join([f"{k}={v}" for k, v in sorted_vars])
                lines.append(line)
        
        return "\n".join(lines) if lines else ""

    def generate_decoration(
        self,
        env_vars: Dict[str, str],
        hidden_vars: List[str],
        group_prefixes: List[str],
        border_char: str = '=',
        align: str = 'left'
    ) -> str:
        """Generates the full multi-line decoration string."""
        if not env_vars:
            return ""
            
        content = self._format_variables(env_vars, hidden_vars, group_prefixes)
        
        if not content:
            return ""
            
        lines = []
        content_lines = content.split('\n')
        
        # Add top border
        lines.append(border_char * self.terminal_width)
        
        # Add content lines
        for line in content_lines:
            lines.append(self._build_line(line, fill_char=' ', align=align))
        
        # Add bottom border
        lines.append(border_char * self.terminal_width)
        
        self._current_decoration = "\n".join(lines)
        return self._current_decoration

    def get_decoration(self) -> Optional[str]:
        """Returns the last generated decoration."""
        return self._current_decoration

    def print_decoration(self):
        """Prints the current decoration to stdout."""
        if self._current_decoration:
            print(self._current_decoration)
