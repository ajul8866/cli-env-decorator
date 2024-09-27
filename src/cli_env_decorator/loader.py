"""Environment variable loader module.

This module handles loading environment variables from a specified file,
supporting various file formats including .env, JSON, and YAML.
It also provides functionality for grouping variables (e.g., for .NET).
"""
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml
except ImportError:
    yaml = None

from .exceptions import LoaderError


class EnvironmentLoader:
    """Loads environment variables from a file.
    
    Supports .env, JSON, and YAML file formats. For .NET-style variables,
    supports dot-notation grouping (e.g., 'ConnectionStrings:DefaultConnection').
    """

    def __init__(self, source_file: Optional[str] = None):
        """Initialize the loader with an optional source file.
        
        Args:
            source_file: Path to the environment file. Defaults to '.env'.
        """
        self.source_file = Path(source_file) if source_file else Path('.env')
        self._variables: Dict[str, Any] = {}

    def load(self) -> Dict[str, Any]:
        """Load variables from the source file.
        
        Returns:
            Dictionary of loaded variables.
            
        Raises:
            LoaderError: If the file cannot be loaded or parsed.
        """
        if not self.source_file.exists():
            raise LoaderError(f"Source file not found: {self.source_file}")
        
        try:
            if self.source_file.suffix == '.json':
                self._variables = self._load_json()
            elif self.source_file.suffix in {'.yaml', '.yml'}:
                if yaml is None:
                    raise LoaderError("PyYAML is required to load YAML files")
                self._variables = self._load_yaml()
            else:
                self._variables = self._load_env()
            return self._variables
        except Exception as e:
            raise LoaderError(f"Failed to load {self.source_file}: {e}")

    def _load_env(self) -> Dict[str, Any]:
        """Load variables from a .env file."""
        variables: Dict[str, Any] = {}
        with open(self.source_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Split on first '='
                if '=' not in line:
                    continue
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes if present
                if ((value.startswith('"') and value.endswith('"')) or
                    (value.startswith("'") and value.endswith("'"))):
                    value = value[1:-1]
                
                variables[key] = value
        
        return variables

    def _load_json(self) -> Dict[str, Any]:
        """Load variables from a JSON file."""
        with open(self.source_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _load_yaml(self) -> Dict[str, Any]:
        """Load variables from a YAML file."""
        with open(self.source_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    @staticmethod
    def flatten_dict(data: Dict[str, Any], separator: str = ':', parent_key: str = '') -> Dict[str, Any]:
        """Flatten a nested dictionary using a separator.
        
        Useful for converting nested structures into .NET-style keys.
        
        Args:
            data: The dictionary to flatten.
            separator: The separator to use between keys.
            parent_key: The parent key prefix.
            
        Returns:
            A flattened dictionary.
        """
        items: Dict[str, Any] = {}
        for key, value in data.items():
            new_key = f"{parent_key}{separator}{key}" if parent_key else key
            if isinstance(value, dict):
                items.update(EnvironmentLoader.flatten_dict(value, separator, new_key))
            else:
                items[new_key] = value
        return items

    def get_variable(self, key: str, default: Any = None) -> Any:
        """Get a variable value by key.
        
        Args:
            key: The variable key.
            default: Default value if key not found.
            
        Returns:
            The variable value or default.
        """
        return self._variables.get(key, default)

    def get_group(self, group_key: str, separator: str = ':') -> Dict[str, Any]:
        """Get a group of variables with a common prefix.
        
        Args:
            group_key: The group prefix (e.g., 'ConnectionStrings').
            separator: The separator used in the keys.
            
        Returns:
            Dictionary of variables in the group, with the prefix removed.
        """
        prefix = f"{group_key}{separator}"
        group_vars = {}
        
        for key, value in self._variables.items():
            if key.startswith(prefix):
                sub_key = key[len(prefix):]
                group_vars[sub_key] = value
        
        return group_vars

    def get_variables(self) -> Dict[str, Any]:
        """Get all loaded variables."""
        return self._variables.copy()

    def set_variable(self, key: str, value: Any) -> None:
        """Set a variable value."""
        self._variables[key] = value

    def clear(self) -> None:
        """Clear all loaded variables."""
        self._variables.clear()
