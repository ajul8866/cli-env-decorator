"""Interactive selection of environment variables to display."""

from typing import Dict, List, Set, Tuple, Any, Optional

from .config import Config
from .loader import EnvLoader


class InteractiveSelector:
    """Handles interactive selection of variables."""

    def __init__(self, config: Config, loader: EnvLoader):
        self.config = config
        self.loader = loader

    def select_variables(self) -> Set[str]:
        """Interactively select which variables to display."""
        all_vars = self._group_variables()
        return self._run_selection(all_vars)

    def _group_variables(self) -> List[Tuple[str, List[str]]]:
        """Group variables for better display."""
        groups = {}
        env_vars = self.loader.get_all_variables()
        
        for key in env_vars:
            if ':' in key:
                group = key.split(':', 1)[0]
                suffix = key.split(':', 1)[1]
                groups.setdefault(group, []).append(f"{group}:{suffix}")
            else:
                groups.setdefault('_ungrouped_', []).append(key)
        
        result = []
        for group_name, keys in groups.items():
            if group_name == '_ungrouped_':
                result.append(('General', sorted(keys)))
            else:
                result.append((group_name, sorted(keys)))
        
        return sorted(result, key=lambda x: x[0])

    def _run_selection(self, groups: List[Tuple[str, List[str]]]) -> Set[str]:
        """Run the interactive selection process."""
        import sys
        import termios
        import tty
        
        selected: Set[str] = set(self.config.display.variables)
        
        print("\nEnvironment Variable Selector")
        print("Use arrow keys to navigate, Space to toggle, Enter to confirm")
        print("\n")
        
        current_row = 0
        all_items = self._flatten_groups(groups)
        
        while True:
            self._display_selection(groups, selected, current_row)
            
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
                
                if ch == '\x1b':
                    ch = sys.stdin.read(2)
                    if ch == '[A':
                        current_row = max(0, current_row - 1)
                    elif ch == '[B':
                        current_row = min(len(all_items) - 1, current_row + 1)
                elif ch == ' ':
                    item = all_items[current_row]
                    if item in selected:
                        selected.remove(item)
                    else:
                        selected.add(item)
                elif ch == '\r' or ch == '\n':
                    break
                elif ch == '\x03':  # Ctrl+C
                    print("\n\nSelection cancelled")
                    return set(self.config.display.variables)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        print("\n\nSelection confirmed!")
        return selected

    def _flatten_groups(self, groups: List[Tuple[str, List[str]]]) -> List[str]:
        """Create a flat list of all items for navigation."""
        items = []
        for _, keys in groups:
            items.extend(keys)
        return items

    def _display_selection(self, groups: List[Tuple[str, List[str]]],
                          selected: Set[str], current_row: int) -> None:
        """Display the current selection state."""
        import sys
        import os
        
        sys.stdout.write('\033[H\033[J')
        
        y = 0
        all_items = self._flatten_groups(groups)
        
        for group_name, keys in groups:
            sys.stdout.write(f"\033[1;36m{group_name}\033[0m\n")
            y += 1
            
            for key in keys:
                marker = '●' if key in selected else '○'
                
                if y == current_row:
                    sys.stdout.write(f"\033[7m  {marker} {key}\033[0m\n")
                else:
                    sys.stdout.write(f"  {marker} {key}\n")
                y += 1
            
            sys.stdout.write("\n")
            y += 1
        
        sys.stdout.flush()
