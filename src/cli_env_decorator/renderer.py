"""Renders environment variables for display in the terminal."""

import math
from typing import Dict, List, Tuple, Optional

from cli_env_decorator.config import Config
from cli_env_decorator.core import EnvironmentManager
from cli_env_decorator.formatter import FormatterFactory
from cli_env_decorator.terminal import TerminalController
from cli_env_decorator.exceptions import RenderingError, ConfigurationError


class Renderer:
    """Renders environment variables into a formatted string for display."""
    
    def __init__(self, config: Config):
        """Initialize the renderer with configuration.
        
        Args:
            config: Configuration instance
        """
        self.config = config
        self.formatter = FormatterFactory.create(config.format)
        self.env_manager = EnvironmentManager(config)
    
    def render(self) -> str:
        """Render the environment variables according to configuration.
        
        Returns:
            Formatted string containing environment variables
            
        Raises:
            RenderingError: If rendering fails
            ConfigurationError: If configuration is invalid
        """
        try:
            if not self.config.enabled:
                return ""
            
            # Get filtered environment variables
            env_vars = self.env_manager.get_filtered_env_vars()
            
            if not env_vars:
                return ""
            
            # Get terminal dimensions
            try:
                columns, _ = TerminalController.get_size()
            except Exception:
                columns = self.config.max_width or 80
            
            # Limit maximum width
            max_width = min(columns, self.config.max_width or columns)
            
            # Format the variables
            return self._format_variables(env_vars, max_width)
        except Exception as e:
            if isinstance(e, (RenderingError, ConfigurationError)):
                raise
            raise RenderingError(f"Failed to render environment: {e}")
    
    def _format_variables(self, env_vars: Dict[str, str], max_width: int) -> str:
        """Format the environment variables into lines.
        
        Args:
            env_vars: Dictionary of environment variables
            max_width: Maximum width for each line
            
        Returns:
            Formatted string
        """
        lines = []
        
        # Group variables by prefix if configured
        if self.config.group_by_prefix:
            grouped = self._group_by_prefix(env_vars)
        else:
            grouped = {'': env_vars}
        
        # Process each group
        for group_name, vars in grouped.items():
            if not vars:
                continue
            
            # Add group name if it exists
            if group_name:
                group_line = self.formatter.format_group(group_name)
                lines.append(group_line)
            
            # Format variables in this group
            group_lines = self._format_variable_group(vars, max_width)
            lines.extend(group_lines)
        
        return '\n'.join(lines)
    
    def _group_by_prefix(self, env_vars: Dict[str, str]) -> Dict[str, Dict[str, str]]:
        """Group variables by common prefix.
        
        Args:
            env_vars: Dictionary of environment variables
            
        Returns:
            Dictionary of grouped variables
        """
        grouped = {}
        
        for key, value in env_vars.items():
            # Find the prefix before the first colon
            if ':' in key:
                prefix = key.split(':', 1)[0]
                suffix = key.split(':', 1)[1]
            
                # Handle .NET style grouping (ConnectionStrings:Default)
                if '__' in suffix:
                    sub_prefix = suffix.split('__', 1)[0]
                    sub_key = suffix.split('__', 1)[1]
                    full_prefix = f"{prefix}:{sub_prefix}"
                else:
                    full_prefix = prefix
                    sub_key = suffix
                
                if full_prefix not in grouped:
                    grouped[full_prefix] = {}
                
                grouped[full_prefix][sub_key] = value
            else:
                # No prefix, put in empty group
                if '' not in grouped:
                    grouped[''] = {}
                
                grouped[''][key] = value
        
        return grouped
    
    def _format_variable_group(self, vars: Dict[str, str], max_width: int) -> List[str]:
        """Format a group of variables into lines.
        
        Args:
            vars: Dictionary of variables to format
            max_width: Maximum width for each line
            
        Returns:
            List of formatted lines
        """
        lines = []
        
        # Calculate column layout
        if self.config.column_layout:
            lines.extend(self._format_columns(vars, max_width))
        else:
            # One variable per line
            for key, value in vars.items():
                formatted = self.formatter.format_variable(key, value)
                if len(formatted) > max_width:
                    # Truncate if too long
                    formatted = formatted[:max_width - 3] + '...'
                lines.append(formatted)
        
        return lines
    
    def _format_columns(self, vars: Dict[str, str], max_width: int) -> List[str]:
        """Format variables in columns.
        
        Args:
            vars: Dictionary of variables to format
            max_width: Maximum width for each line
            
        Returns:
            List of formatted lines
        """
        lines = []
        
        # Calculate optimal number of columns
        items = list(vars.items())
        if not items:
            return lines
        
        # Find the best column count
        max_key_width = max(len(key) for key, _ in items)
        separator_width = len(self.config.column_separator)
        min_item_width = max_key_width + separator_width + 10  # Minimum value width
        
        # Calculate number of columns that fits
        num_columns = max(1, min(self.config.max_columns, max_width // (min_item_width + 2)))
        
        # Group items by rows
        rows = math.ceil(len(items) / num_columns)
        
        # Calculate column widths
        col_widths = [0] * num_columns
        for i in range(num_columns):
            col_items = items[i * rows:(i + 1) * rows] if i < num_columns - 1 else items[i * rows:]
            if col_items:
                col_widths[i] = max(len(key) for key, _ in col_items) + separator_width + 3
        
        # Format each row
        for row in range(rows):
            row_items = []
            for col in range(num_columns):
                idx = col * rows + row
                if idx < len(items):
                    key, value = items[idx]
                    col_width = col_widths[col] if col < num_columns - 1 else 0
                    formatted = self.formatter.format_variable(key, value, col_width)
                    row_items.append(formatted)
            
            if row_items:
                lines.append(''.join(row_items))
        
        return lines
    
    def preview(self, max_width: Optional[int] = None) -> str:
        """Preview the rendered output with optional width override.
        
        Args:
            max_width: Optional width override
            
        Returns:
            Preview of rendered output
        """
        if max_width:
            original_max_width = self.config.max_width
            self.config.max_width = max_width
            try:
                return self.render()
            finally:
                self.config.max_width = original_max_width
        else:
            return self.render()
