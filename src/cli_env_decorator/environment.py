"""Environment variable management and display."""
from typing import Dict, Optional

from .config import Config
from .loader import EnvironmentLoader
from .terminal import Terminal


class Environment:
    """Manages environment variables and their display."""

    def __init__(self, loader: EnvironmentLoader, config: Config, terminal: Terminal):
        self.loader = loader
        self.config = config
        self.terminal = terminal

    def get_display_variables(self) -> Dict[str, str]:
        """Get environment variables that should be displayed."""
        env_vars = self.loader.get_variables()

        if not self.config.display_variables:
            # Display all loaded variables
            return env_vars

        display_vars = {}
        for var_pattern in self.config.display_variables:
            if var_pattern in env_vars:
                display_vars[var_pattern] = env_vars[var_pattern]
            else:
                # Try to find variables matching the pattern
                matches = [
                    (k, v) for k, v in env_vars.items()
                    if var_pattern in k or k.endswith(var_pattern)
                ]
                display_vars.update(dict(matches))

        return display_vars

    def format_variable(self, key: str, value: str) -> str:
        """Format a key-value pair for display."""
        # Apply value masking if configured
        masked_value = self._mask_sensitive_value(key, value)

        # Apply custom formatting if configured
        format_rule = self.config.formatting_rules.get(key)
        if format_rule:
            return format_rule.format(
                key=key,
                value=masked_value,
                **self.loader.get_variables()
            )

        # Default formatting
        return f"{key}: {masked_value}"

    def _mask_sensitive_value(self, key: str, value: str) -> str:
        """Mask sensitive values based on configuration."""
        if any(pattern.lower() in key.lower() for pattern in self.config.sensitive_patterns):
            if len(value) <= 4:
                return "*" * len(value)
            return value[:2] + "*" * (len(value) - 4) + value[-2:]
        return value
