"""Interactive configuration utilities."""

import os
from pathlib import Path
from typing import Any, Dict, List

from .config import ConfigManager
from .io import IOManager
from .loader import EnvLoader


class InteractiveEditor:
    """Manages interactive configuration sessions."""

    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.io = IOManager()

    def configure_display_variables(self) -> List[str]:
        """Interactively select which variables to display."""
        config = self.config_manager.load_config()
        loader = EnvLoader()
        
        try:
            env_file = config.get('env_file', '.env')
            env_data = loader.load_file(Path(env_file))
            all_vars = sorted(list(env_data.keys()))
        except Exception as e:
            self.io.print_error(f"Failed to load environment variables: {e}")
            return []

        current_display = set(config.get('display', []))
        
        self.io.print_info("\nAvailable environment variables:")
        for i, var in enumerate(all_vars, 1):
            status = "[DISPLAYED]" if var in current_display else "[HIDDEN]"
            self.io.print_info(f"  {i:2d}. {var:<40} {status}")

        self.io.print_info("\nSelect variables to display (comma-separated numbers, 'a' for all):")
        
        while True:
            selection = self.io.get_input("Selection (or Enter to finish): ").strip()
            
            if not selection:
                break
            
            if selection.lower() == 'a':
                selected_vars = all_vars
                break
            
            try:
                indices = [int(x.strip()) - 1 for x in selection.split(',')]
                selected_vars = []
                for idx in indices:
                    if 0 <= idx < len(all_vars):
                        selected_vars.append(all_vars[idx])
                    else:
                        self.io.print_error(f"Invalid index: {idx + 1}")
                break
            except ValueError:
                self.io.print_error("Please enter valid numbers separated by commas")

        if 'selected_vars' in locals():
            config['display'] = selected_vars
            self.config_manager.save_config(config)
            self.io.print_success(f"Updated display variables: {', '.join(selected_vars)}")
            return selected_vars
        
        return list(current_display)

    def configure_groups(self) -> Dict[str, List[str]]:
        """Interactively configure variable grouping."""
        config = self.config_manager.load_config()
        loader = EnvLoader()
        
        try:
            env_file = config.get('env_file', '.env')
            env_data = loader.load_file(Path(env_file))
            all_vars = sorted(list(env_data.keys()))
        except Exception as e:
            self.io.print_error(f"Failed to load environment variables: {e}")
            return {}

        current_groups = config.get('groups', {})
        
        self.io.print_info("\nCurrent variable groups:")
        for group_name, patterns in current_groups.items():
            self.io.print_info(f"  {group_name}: {', '.join(patterns)}")

        self.io.print_info("\nEnvironment variables available for grouping:")
        for i, var in enumerate(all_vars, 1):
            self.io.print_info(f"  {i:2d}. {var}")

        groups = {}
        
        while True:
            group_name = self.io.get_input("\nEnter group name (or Enter to finish): ").strip()
            
            if not group_name:
                break
            
            patterns = []
            while True:
                pattern = self.io.get_input(
                    f"  Add pattern for '{group_name}' (supports wildcards, Enter to finish): "
                ).strip()
                
                if not pattern:
                    break
                
                patterns.append(pattern)
                
                matched = [v for v in all_vars if pattern.replace('*', '') in v]
                self.io.print_info(f"    Pattern matches: {', '.join(matched)}")
            
            if patterns:
                groups[group_name] = patterns
                self.io.print_success(f"Created group '{group_name}' with {len(patterns)} patterns")
            else:
                self.io.print_warning(f"No patterns defined for group '{group_name}'")

        if groups:
            config['groups'] = groups
            self.config_manager.save_config(config)
            self.io.print_success(f"Updated {len(groups)} variable groups")
        
        return groups

    def configure_format(self) -> Dict[str, Any]:
        """Interactively configure display formatting."""
        config = self.config_manager.load_config()
        format_config = config.get('format', {})
        
        self.io.print_info("\nCurrent format settings:")
        for key, value in format_config.items():
            self.io.print_info(f"  {key}: {value}")

        self.io.print_info("\nConfigure format options:")
        
        # Configure title
        current_title = format_config.get('title', 'Environment Variables')
        title = self.io.get_input(f"Title [{current_title}]: ").strip()
        if title:
            format_config['title'] = title

        # Configure max width
        current_width = format_config.get('max_width', 80)
        while True:
            width_input = self.io.get_input(f"Max width [{current_width}]: ").strip()
            if not width_input:
                break
            try:
                width = int(width_input)
                if width > 0:
                    format_config['max_width'] = width
                    break
                else:
                    self.io.print_error("Width must be positive")
            except ValueError:
                self.io.print_error("Please enter a valid number")

        # Configure padding
        current_padding = format_config.get('padding', 1)
        while True:
            padding_input = self.io.get_input(f"Padding [{current_padding}]: ").strip()
            if not padding_input:
                break
            try:
                padding = int(padding_input)
                if padding >= 0:
                    format_config['padding'] = padding
                    break
                else:
                    self.io.print_error("Padding must be non-negative")
            except ValueError:
                self.io.print_error("Please enter a valid number")

        # Configure border
        current_border = format_config.get('border', True)
        border_input = self.io.get_input(f"Show border (y/n) [{'y' if current_border else 'n'}]: ").strip().lower()
        if border_input in ['y', 'n']:
            format_config['border'] = border_input == 'y'

        # Configure colors
        self.io.print_info("\nColor settings:")
        color_keys = ['title_color', 'key_color', 'value_color', 'border_color']
        default_colors = {
            'title_color': 'cyan',
            'key_color': 'yellow',
            'value_color': 'green',
            'border_color': 'blue'
        }
        
        for color_key in color_keys:
            current_color = format_config.get(color_key, default_colors[color_key])
            color = self.io.get_input(f"  {color_key.replace('_', ' ').title()} [{current_color}]: ").strip()
            if color:
                format_config[color_key] = color

        config['format'] = format_config
        self.config_manager.save_config(config)
        self.io.print_success("Updated format settings")
        
        return format_config

    def configure_env_file(self) -> str:
        """Interactively select environment file."""
        config = self.config_manager.load_config()
        current_file = config.get('env_file', '.env')
        
        self.io.print_info(f"\nCurrent environment file: {current_file}")
        
        # List common environment files
        common_files = ['.env', '.env.local', '.env.development', '.env.production']
        existing_files = [f for f in common_files if os.path.exists(f)]
        
        if existing_files:
            self.io.print_info("Available environment files:")
            for i, file in enumerate(existing_files, 1):
                self.io.print_info(f"  {i}. {file}")
        
        env_file = self.io.get_input("Enter environment file path: ").strip()
        
        if not env_file and existing_files:
            self.io.print_info("Select from available files:")
            selection = self.io.get_input("Number (or Enter to keep current): ").strip()
            
            if selection.isdigit():
                idx = int(selection) - 1
                if 0 <= idx < len(existing_files):
                    env_file = existing_files[idx]

        if env_file:
            config['env_file'] = env_file
            self.config_manager.save_config(config)
            self.io.print_success(f"Updated environment file to: {env_file}")
            return env_file
        
        return current_file

    def run_interactive_config(self) -> Dict[str, Any]:
        """Run interactive configuration menu."""
        self.io.print_info("\n=== Interactive Configuration ===")
        
        while True:
            self.io.print_info("\nConfiguration options:")
            self.io.print_info("  1. Select display variables")
            self.io.print_info("  2. Configure variable groups")
            self.io.print_info("  3. Format settings")
            self.io.print_info("  4. Environment file")
            self.io.print_info("  5. View current configuration")
            self.io.print_info("  0. Exit")
            
            choice = self.io.get_input("\nSelect option [0-5]: ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self.configure_display_variables()
            elif choice == '2':
                self.configure_groups()
            elif choice == '3':
                self.configure_format()
            elif choice == '4':
                self.configure_env_file()
            elif choice == '5':
                config = self.config_manager.load_config()
                self.io.print_info("\nCurrent configuration:")
                for key, value in config.items():
                    self.io.print_info(f"  {key}: {value}")
            else:
                self.io.print_error("Invalid option")
        
        return self.config_manager.load_config()
