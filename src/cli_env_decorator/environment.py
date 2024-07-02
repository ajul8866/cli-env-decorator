"""Environment variable management and loading functionality."""

import os
from typing import Any, Dict, List, Optional, Tuple, Union

from .loader import EnvironmentLoader
from .config import Config, GroupConfig


class Variable:
    """Represents a single environment variable with its metadata."""

    def __init__(self, key: str, value: str, group: Optional[str] = None):
        self.key = key
        self.value = value
        self.group = group

    def __repr__(self) -> str:
        group_str = f" (group: {self.group})" if self.group else ""
        return f"Variable(key='{self.key}', value='*****', group='{self.group}')"

    def display_value(self, max_length: int = 50) -> str:
        """Get a display-safe version of the variable value."""
        if self.value is None:
            return "<none>"
        if len(self.value) > max_length:
            return f"{self.value[:max_length-3]}..."
        return self.value


class GroupedVariables:
    """Manages grouped variables like .NET connection strings."""

    def __init__(self, group_prefix: str = ""):
        self.group_prefix = group_prefix
        self.groups: Dict[str, Dict[str, Variable]] = {}

    def add(self, key: str, value: str) -> None:
        """Add a variable to the appropriate group."""
        if ":" in key:
            # Handle .NET style grouping (e.g., "ConnectionStrings:Default")
            parts = key.split(":", 1)
            group_name = parts[0]
            var_name = parts[1]
        elif self.group_prefix and key.startswith(self.group_prefix):
            # Handle custom prefix grouping
            group_name = self.group_prefix
            var_name = key[len(self.group_prefix):].lstrip("_:")
        else:
            # No grouping
            group_name = ""
            var_name = key

        variable = Variable(key, value, group_name if group_name else None)

        if group_name:
            if group_name not in self.groups:
                self.groups[group_name] = {}
            self.groups[group_name][var_name] = variable
        else:
            # Add to root group for ungrouped variables
            if "" not in self.groups:
                self.groups[""] = {}
            self.groups[""][key] = variable

    def get_group(self, group_name: str) -> Dict[str, Variable]:
        """Get all variables in a specific group."""
        return self.groups.get(group_name, {})

    def get_all(self) -> Dict[str, Dict[str, Variable]]:
        """Get all groups and their variables."""
        return self.groups.copy()

    def get_flat(self) -> List[Variable]:
        """Get all variables as a flat list."""
        return [var for group in self.groups.values() for var in group.values()]


class EnvironmentManager:
    """Manages environment variables from various sources."""

    def __init__(self, config: Config):
        self.config = config
        self.loader = EnvironmentLoader()
        self.variables: Dict[str, Any] = {}
        self.grouped_vars = GroupedVariables(config.group.prefix)
        self._load_variables()

    def _load_variables(self) -> None:
        """Load variables from all configured sources."""
        # Load from environment file if specified
        if self.config.loader.file_path:
            env_vars = self.loader.load_from_file(
                self.config.loader.file_path,
                prefix=self.config.loader.prefix,
                required_only=False
            )
            self.variables.update(env_vars)

        # Load environment variables with prefix if specified
        if self.config.loader.prefix:
            prefixed_vars = self.loader.load_from_env(
                self.config.loader.prefix,
                required_only=False
            )
            self.variables.update(prefixed_vars)

        # Add variables to grouped structure
        for key, value in self.variables.items():
            self.grouped_vars.add(key, str(value))

    def get_selected_variables(self) -> List[Variable]:
        """Get variables based on configuration selection."""
        selected_vars = []

        # If specific variables are configured
        if self.config.selector.variables:
            for var_config in self.config.selector.variables:
                var = self._find_variable(var_config.key)
                if var:
                    selected_vars.append(var)
        else:
            # Use all available variables
            selected_vars = self.grouped_vars.get_flat()

        # Apply filters if configured
        if self.config.selector.patterns:
            selected_vars = self._apply_filters(selected_vars, self.config.selector.patterns)

        return selected_vars

    def _find_variable(self, key: str) -> Optional[Variable]:
        """Find a variable by its key."""
        # Check in grouped variables first
        for group_vars in self.grouped_vars.groups.values():
            if key in group_vars:
                return group_vars[key]

        # Check in root variables
        if key in self.variables:
            return Variable(key, str(self.variables[key]))

        return None

    def _apply_filters(self, variables: List[Variable], patterns: List[str]) -> List[Variable]:
        """Apply include/exclude patterns to variable selection."""
        filtered_vars = []
        for var in variables:
            include = True
            for pattern in patterns:
                if pattern.startswith("!"):
                    # Exclude pattern
                    if pattern[1:] in var.key:
                        include = False
                        break
                else:
                    # Include pattern
                    if pattern in var.key:
                        include = True
                        break

            if include:
                filtered_vars.append(var)

        return filtered_vars

    def get_grouped_display(self) -> Dict[str, List[Tuple[str, str]]]:
        """Get variables formatted for grouped display."""
        display_groups = {}

        for group_name, variables in self.grouped_vars.get_all().items():
            group_vars = []
            for var_name, var in variables.items():
                display_value = var.display_value(self.config.display.max_value_length)
                group_vars.append((var_name, display_value))
            display_groups[group_name] = group_vars

        return display_groups

    def reload(self) -> None:
        """Reload environment variables from sources."""
        self.variables.clear()
        self.grouped_vars = GroupedVariables(self.config.group.prefix)
        self._load_variables()

    def get_variable_names(self) -> List[str]:
        """Get list of all available variable names."""
        return list(self.variables.keys())

    def has_variable(self, key: str) -> bool:
        """Check if a variable exists."""
        return key in self.variables

    def get_variable(self, key: str, default: Any = None) -> Any:
        """Get a variable value with optional default."""
        return self.variables.get(key, default)

    def set_variable(self, key: str, value: Any) -> None:
        """Set a variable value."""
        self.variables[key] = value
        self.grouped_vars.add(key, str(value))
