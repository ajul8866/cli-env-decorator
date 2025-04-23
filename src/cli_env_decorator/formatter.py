"""String formatting utilities for display."""

import os
import re
from typing import Dict, Any, Optional


class SafeFormatter:
    """A safe string formatter that only allows variable substitution from a specific context."""
    
    def __init__(self, context: Optional[Dict[str, Any]] = None):
        """Initialize the formatter with a context dictionary.
        
        Args:
            context: Dictionary of variables available for substitution
        """
        self.context = context or {}
    
    def format(self, template: str) -> str:
        """Format a string template using only variables from the context.
        
        Args:
            template: String template with {variable} placeholders
            
        Returns:
            Formatted string with variables substituted
            
        Raises:
            ValueError: If template contains invalid variables
        """
        if not template:
            return template
            
        # Find all variables in the template
        pattern = re.compile(r'\{([^{}]+)\}')
        matches = pattern.findall(template)
        
        # Check if all variables exist in context
        for var in matches:
            # Only allow simple variable names (no attributes or indexing)
            if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', var):
                raise ValueError(f"Invalid variable name in template: {var}")
            if var not in self.context:
                raise ValueError(f"Variable '{var}' not found in context")
        
        # Perform safe substitution
        try:
            return template.format(**self.context)
        except KeyError as e:
            raise ValueError(f"Variable {e} not found in context")
        except Exception as e:
            raise ValueError(f"Error formatting template: {e}")


class EnvFormatter:
    """Formats environment variables for display."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the formatter with configuration.
        
        Args:
            config: Formatting configuration
        """
        self.config = config or {}
        self._format_cache = {}
    
    def format_key_value(self, key: str, value: str) -> str:
        """Format a key-value pair for display.
        
        Args:
            key: Environment variable key
            value: Environment variable value
            
        Returns:
            Formatted string
        """
        # Get format template
        template = self.config.get("key_value_template", "{key}: {value}")
        
        # Prepare context for formatting
        context = {
            "key": key,
            "value": value
        }
        
        # Add any additional context variables
        context.update(self.config.get("context", {}))
        
        # Use safe formatter
        formatter = SafeFormatter(context)
        return formatter.format(template)
    
    def format_display_name(self, display_name: str) -> str:
        """Format a display name.
        
        Args:
            display_name: Raw display name
            
        Returns:
            Formatted display name
        """
        # Get display name template
        template = self.config.get("display_name_template", "{name}")
        
        # Prepare context
        context = {
            "name": display_name
        }
        
        # Add any additional context variables
        context.update(self.config.get("context", {}))
        
        # Use safe formatter
        formatter = SafeFormatter(context)
        return formatter.format(template)
