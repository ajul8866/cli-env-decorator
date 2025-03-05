"""Interactive mode for selecting environment variables to display."""

import sys
from typing import Dict, List, Optional, Tuple

try:
    from .io import IOManager
except ImportError:
    # Fallback for when running as a module
    from cli_env_decorator.io import IOManager


class VariableSelector:
    """Handles interactive selection of environment variables."""

    def __init__(self, io_manager: Optional[IOManager] = None):
        self.io = io_manager or IOManager()

    def select_variables(
        self, available_vars: Dict[str, str],
        default_selection: Optional[List[str]] = None
    ) -> List[str]:
        """Allow user to interactively select variables to display.
        
        Args:
            available_vars: Dictionary of available environment variables
            default_selection: List of default variable keys to pre-select
            
        Returns:
            List of selected variable keys
        """
        if not available_vars:
            self.io.error("No environment variables available to select from")
            return []

        # Pre-process variables with grouping support
        grouped_vars = self._group_variables(available_vars)
        flat_vars = [(k, v) for group in grouped_vars.values() for k, v in group[1]]
        
        # Apply default selection
        selected_keys = set(default_selection or [])
        
        self.io.info(f"\nSelect environment variables to display (Space to toggle, Enter to confirm):\n")
        
        while True:
            self._display_selections(flat_vars, selected_keys)
            self._display_controls()
            
            try:
                choice = self.io.prompt("\nEnter choice").strip().lower()
                
                if choice == '':
                    break
                elif choice.isdigit():
                    idx = int(choice)
                    if 0 <= idx < len(flat_vars):
                        key = flat_vars[idx][0]
                        if key in selected_keys:
                            selected_keys.remove(key)
                        else:
                            selected_keys.add(key)
                    else:
                        self.io.warning(f"Invalid selection. Choose 0-{len(flat_vars)-1}")
                elif choice == 'a':
                    selected_keys.update(k for k, _ in flat_vars)
                elif choice == 'n':
                    selected_keys.clear()
                elif choice == 'q':
                    return []
                elif choice == '?':
                    continue
                else:
                    self.io.warning("Invalid option. Use ? for help.")
                    
            except (ValueError, KeyboardInterrupt):
                self.io.warning("\nSelection cancelled")
                return []
        
        return sorted(selected_keys)

    def _group_variables(self, variables: Dict[str, str]) -> Dict[str, Tuple[str, List[Tuple[str, str]]]]:
        """Group variables by common prefixes for better organization.
        
        Args:
            variables: Dictionary of environment variables
            
        Returns:
            Dictionary with group names and list of (key, value) tuples
        """
        groups = {}
        
        for key, value in variables.items():
            if ':' in key:
                # .NET style grouping (e.g., ConnectionStrings:Default)
                group_name = key.split(':')[0]
            elif '_' in key:
                # Traditional underscore grouping
                parts = key.split('_')
                if len(parts) > 1 and len(parts[0]) > 2:  # Avoid single-letter prefixes
                    group_name = parts[0]
                else:
                    group_name = 'Miscellaneous'
            else:
                group_name = 'Miscellaneous'
            
            if group_name not in groups:
                groups[group_name] = (group_name, [])
            groups[group_name][1].append((key, value))
        
        # Sort groups by name and items within groups
        for group_name in groups:
            groups[group_name][1].sort(key=lambda x: x[0])
        
        return dict(sorted(groups.items()))

    def _display_selections(self, variables: List[Tuple[str, str]], selected_keys: set) -> None:
        """Display the current selection state.
        
        Args:
            variables: List of (key, value) tuples
            selected_keys: Set of currently selected keys
        """
        self.io.clear()
        self.io.success("Environment Variable Selection\n")
        
        if not variables:
            self.io.warning("No variables available")
            return
        
        max_key_len = max(len(k) for k, _ in variables)
        
        for idx, (key, value) in enumerate(variables):
            status = "\u2713" if key in selected_keys else " "
            display_key = key.ljust(max_key_len)
            
            # Truncate long values for display
            display_value = value[:40]
            if len(value) > 40:
                display_value += "..."
            
            color = "green" if key in selected_keys else "white"
            self.io.print(f"  [{idx:2d}] {status} {display_key} : {display_value}", color=color)

    def _display_controls(self) -> None:
        """Display the control instructions."""
        controls = [
            "\nControls:",
            "  Number     - Toggle variable selection",
            "  A          - Select all",
            "  N          - Deselect all",
            "  Enter      - Confirm selection",
            "  Q          - Quit without saving",
            "  ?          - Show this help"
        ]
        
        for control in controls:
            self.io.print(control, color="cyan")


class InteractiveMode:
    """Manages the interactive configuration flow."""

    def __init__(self, io_manager: Optional[IOManager] = None):
        self.io = io_manager or IOManager()
        self.selector = VariableSelector(io_manager)

    def configure_interactively(self, config) -> bool:
        """Guide user through interactive configuration.
        
        Args:
            config: The configuration object to modify
            
        Returns:
            True if configuration was saved, False if cancelled
        """
        try:
            self.io.info("\n=== Interactive Configuration ===")
            self.io.info("Let's set up your environment variable display preferences\n")
            
            # Step 1: Load available variables
            try:
                from .loader import EnvLoader
                loader = EnvLoader()
                env_vars = loader.load_from_file(config.env_file)
                
                if not env_vars:
                    self.io.error(f"No variables found in {config.env_file}")
                    return False
                    
                self.io.success(f"Loaded {len(env_vars)} variables from {config.env_file}")
                
            except Exception as e:
                self.io.error(f"Failed to load environment file: {e}")
                return False
            
            # Step 2: Select variables to display
            selected_vars = self.selector.select_variables(
                env_vars,
                default_selection=getattr(config, 'display_vars', [])
            )
            
            if not selected_vars:
                self.io.warning("No variables selected. Configuration cancelled.")
                return False
            
            # Step 3: Configure display options
            display_config = self._configure_display_options()
            if not display_config:
                return False
            
            # Step 4: Save configuration
            self.io.info("\nSaving configuration...")
            config.display_vars = selected_vars
            config.update(display_config)
            
            try:
                config.save()
                self.io.success(f"Configuration saved to {config.config_file}")
                return True
                
            except Exception as e:
                self.io.error(f"Failed to save configuration: {e}")
                return False
                
        except KeyboardInterrupt:
            self.io.warning("\nConfiguration cancelled by user")
            return False

    def _configure_display_options(self) -> Optional[dict]:
        """Configure display options interactively.
        
        Returns:
            Dictionary of display options or None if cancelled
        """
        options = {}
        
        try:
            # Position
            positions = ['bottom', 'top', 'left', 'right']
            self.io.info("\nDisplay position:")
            for i, pos in enumerate(positions):
                self.io.print(f"  [{i}] {pos}")
            
            pos_choice = self.io.prompt("Select position (default: bottom)").strip()
            if pos_choice and pos_choice.isdigit() and 0 <= int(pos_choice) < len(positions):
                options['position'] = positions[int(pos_choice)]
            else:
                options['position'] = 'bottom'
            
            # Style
            styles = ['minimal', 'compact', 'detailed', 'colorful']
            self.io.info("\nDisplay style:")
            for i, style in enumerate(styles):
                self.io.print(f"  [{i}] {style}")
            
            style_choice = self.io.prompt("Select style (default: minimal)").strip()
            if style_choice and style_choice.isdigit() and 0 <= int(style_choice) < len(styles):
                options['style'] = styles[int(style_choice)]
            else:
                options['style'] = 'minimal'
            
            # Colors
            use_colors = self.io.prompt("Use colors? (y/N)", default='n').strip().lower()
            options['colors'] = use_colors == 'y'
            
            return options
            
        except (ValueError, KeyboardInterrupt):
            return None