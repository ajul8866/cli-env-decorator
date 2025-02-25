"""Variable transformation and formatting functionality.

This module provides utilities to transform and format environment variables
before they are displayed in the terminal decoration. It supports transformations
like masking sensitive values, applying prefixes/suffixes, and custom formatting.
"""

import re
import json
from typing import Dict, Any, Optional, Callable, Union
from .exceptions import FormatterError


class VariableFormatter:
    """Handles transformation and formatting of environment variables.
    
    Supports various transformations like masking, truncation, prefix/suffix
    application, and custom formatting based on configuration.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the formatter with optional configuration.
        
        Args:
            config: Configuration dictionary containing formatting rules
        """
        self.config = config or {}
        self._setup_default_transformations()
        self._setup_custom_transformations()
    
    def _setup_default_transformations(self):
        """Setup default transformation functions."""
        self._transformations = {
            'mask': self._mask_value,
            'truncate': self._truncate_value,
            'uppercase': self._uppercase_value,
            'lowercase': self._lowercase_value,
            'prefix': self._add_prefix,
            'suffix': self._add_suffix,
            'format_json': self._format_as_json,
            'format_url': self._format_as_url,
        }
    
    def _setup_custom_transformations(self):
        """Setup custom transformations from config."""
        custom_transforms = self.config.get('custom_transformations', {})
        for name, transform_config in custom_transforms.items():
            if isinstance(transform_config, str):
                # Simple regex replacement
                pattern = transform_config
                self._transformations[name] = lambda v, p=pattern: re.sub(p, '***', v)
            elif isinstance(transform_config, dict):
                # Complex transformation with multiple steps
                steps = transform_config.get('steps', [])
                self._transformations[name] = self._create_multi_step_transform(steps)
    
    def _create_multi_step_transform(self, steps: list) -> Callable:
        """Create a transformation function from multiple steps."""
        def transform(value: str) -> str:
            result = value
            for step in steps:
                step_type = step.get('type')
                if step_type in self._transformations:
                    params = step.get('params', {})
                    if isinstance(params, dict):
                        result = self._transformations[step_type](result, **params)
                    else:
                        result = self._transformations[step_type](result)
            return result
        return transform
    
    def format_variable(self, key: str, value: str, var_config: Optional[Dict] = None) -> Dict[str, Any]:
        """Format a single environment variable based on configuration.
        
        Args:
            key: The variable key/name
            value: The variable value
            var_config: Optional configuration for this specific variable
            
        Returns:
            Dictionary containing formatted key, value, and metadata
        """
        if not isinstance(value, str):
            value = str(value)
        
        # Get variable-specific config or use defaults
        var_config = var_config or {}
        transformations = var_config.get('transformations', [])
        display_key = var_config.get('display_name', key)
        
        try:
            # Apply transformations
            formatted_value = value
            transformation_log = []
            
            for transform_name in transformations:
                if transform_name in self._transformations:
                    old_value = formatted_value
                    formatted_value = self._transformations[transform_name](formatted_value, var_config)
                    transformation_log.append(f"{transform_name}: '{old_value}' -> '{formatted_value}'")
            
            # Get display format
            display_format = var_config.get('display_format', '{key}: {value}')
            display_value = display_format.format(key=display_key, value=formatted_value)
            
            return {
                'original_key': key,
                'display_key': display_key,
                'original_value': value,
                'formatted_value': formatted_value,
                'display_value': display_value,
                'transformations_applied': transformations,
                'transformation_log': transformation_log,
            }
        except Exception as e:
            raise FormatterError(f"Failed to format variable '{key}': {str(e)}") from e
    
    def _mask_value(self, value: str, config: Optional[Dict] = None) -> str:
        """Mask sensitive values in the string."""
        config = config or {}
        mask_char = config.get('mask_char', '*')
        show_last = config.get('show_last', 4)
        show_first = config.get('show_first', 0)
        
        if len(value) <= show_first + show_last:
            return mask_char * len(value)
        
        if show_first > 0 and show_last > 0:
            return value[:show_first] + mask_char * (len(value) - show_first - show_last) + value[-show_last:]
        elif show_last > 0:
            return mask_char * (len(value) - show_last) + value[-show_last:]
        elif show_first > 0:
            return value[:show_first] + mask_char * (len(value) - show_first)
        else:
            return mask_char * len(value)
    
    def _truncate_value(self, value: str, config: Optional[Dict] = None) -> str:
        """Truncate long values."""
        config = config or {}
        max_length = config.get('max_length', 50)
        suffix = config.get('suffix', '...')
        
        if len(value) <= max_length:
            return value
        
        return value[:max_length - len(suffix)] + suffix
    
    def _uppercase_value(self, value: str, config: Optional[Dict] = None) -> str:
        """Convert value to uppercase."""
        return value.upper()
    
    def _lowercase_value(self, value: str, config: Optional[Dict] = None) -> str:
        """Convert value to lowercase."""
        return value.lower()
    
    def _add_prefix(self, value: str, config: Optional[Dict] = None) -> str:
        """Add a prefix to the value."""
        config = config or {}
        prefix = config.get('prefix', '')
        return prefix + value
    
    def _add_suffix(self, value: str, config: Optional[Dict] = None) -> str:
        """Add a suffix to the value."""
        config = config or {}
        suffix = config.get('suffix', '')
        return value + suffix
    
    def _format_as_json(self, value: str, config: Optional[Dict] = None) -> str:
        """Format value as pretty-printed JSON if it's valid JSON."""
        try:
            parsed = json.loads(value)
            indent = config.get('indent', 2) if config else 2
            return json.dumps(parsed, indent=indent)
        except (json.JSONDecodeError, TypeError):
            return value
    
    def _format_as_url(self, value: str, config: Optional[Dict] = None) -> str:
        """Format value as a URL, masking credentials if present."""
        # Basic URL pattern to detect credentials
        url_pattern = r'^(https?://)([^:]+):([^@]+)@(.+)$'
        match = re.match(url_pattern, value)
        
        if match:
            protocol = match.group(1)
            username = match.group(2)
            masked_password = '*' * len(match.group(3))
            rest = match.group(4)
            return f"{protocol}{username}:{masked_password}@{rest}"
        
        return value
    
    def apply_group_formatting(self, variables: Dict[str, Dict], group_config: Optional[Dict] = None) -> Dict[str, Dict]:
        """Apply group-level formatting to a collection of variables.
        
        Args:
            variables: Dictionary of formatted variables
            group_config: Optional group-level configuration
            
        Returns:
            Dictionary with group formatting applied
        """
        if not group_config:
            return variables
        
        formatted_vars = {}
        group_prefix = group_config.get('key_prefix', '')
        group_suffix = group_config.get('key_suffix', '')
        
        for key, var_data in variables.items():
            new_key = group_prefix + var_data['display_key'] + group_suffix
            var_data = var_data.copy()
            var_data['display_key'] = new_key
            formatted_vars[key] = var_data
        
        return formatted_vars


def create_formatter(config: Optional[Dict] = None) -> VariableFormatter:
    """Factory function to create a VariableFormatter instance.
    
    Args:
        config: Optional configuration dictionary
        
    Returns:
        Configured VariableFormatter instance
    """
    return VariableFormatter(config)
