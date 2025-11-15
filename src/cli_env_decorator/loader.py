"""Loader module for reading environment variables from various file formats."""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml
from dotenv import dotenv_values

from cli_env_decorator.exceptions import ConfigError
from cli_env_decorator.models import VariableInfo


class EnvironmentLoader:
    """Handles loading environment variables from various file formats."""

    def __init__(self, file_path: Union[str, Path]):
        """Initialize the loader with a file path.
        
        Args:
            file_path: Path to the environment file
        """
        self.file_path = Path(file_path)
        self._validate_file()

    def _validate_file(self) -> None:
        """Validate that the file exists and is readable."""
        if not self.file_path.exists():
            raise ConfigError(f"Environment file not found: {self.file_path}")
        if not self.file_path.is_file():
            raise ConfigError(f"Path is not a file: {self.file_path}")
        if not os.access(self.file_path, os.R_OK):
            raise ConfigError(f"File is not readable: {self.file_path}")

    def load_variables(self) -> Dict[str, str]:
        """Load variables from the file based on its format.
        
        Returns:
            Dictionary of variable names to values
        """
        suffix = self.file_path.suffix.lower()
        
        if suffix == '.env':
            return self._load_env_file()
        elif suffix in ('.yml', '.yaml'):
            return self._load_yaml_file()
        elif suffix == '.json':
            return self._load_json_file()
        elif suffix in ('.ini', '.cfg', '.conf'):
            return self._load_ini_file()
        else:
            raise ConfigError(f"Unsupported file format: {suffix}")

    def _load_env_file(self) -> Dict[str, str]:
        """Load variables from a .env file."""
        try:
            return dotenv_values(self.file_path)
        except Exception as e:
            raise ConfigError(f"Error loading .env file: {e}")

    def _load_yaml_file(self) -> Dict[str, str]:
        """Load variables from a YAML file."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
            
            if not isinstance(data, dict):
                raise ConfigError("YAML file must contain a dictionary")
            
            return self._flatten_dict(data)
        except yaml.YAMLError as e:
            raise ConfigError(f"Invalid YAML format: {e}")
        except Exception as e:
            raise ConfigError(f"Error loading YAML file: {e}")

    def _load_json_file(self) -> Dict[str, str]:
        """Load variables from a JSON file."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, dict):
                raise ConfigError("JSON file must contain a dictionary")
            
            return self._flatten_dict(data)
        except json.JSONDecodeError as e:
            raise ConfigError(f"Invalid JSON format: {e}")
        except Exception as e:
            raise ConfigError(f"Error loading JSON file: {e}")

    def _load_ini_file(self) -> Dict[str, str]:
        """Load variables from an INI file."""
        try:
            import configparser
            
            config = configparser.ConfigParser()
            config.read(self.file_path, encoding='utf-8')
            
            result: Dict[str, str] = {}
            for section in config.sections():
                for key, value in config[section].items():
                    # Use section:key format for INI files
                    result[f"{section}:{key}"] = str(value)
            
            return result
        except Exception as e:
            raise ConfigError(f"Error loading INI file: {e}")

    def _flatten_dict(self, data: Dict[str, Any], prefix: str = '', separator: str = ':') -> Dict[str, str]:
        """Flatten nested dictionary using separator for keys.
        
        Args:
            data: Dictionary to flatten
            prefix: Prefix for nested keys
            separator: Separator for nested keys (default: ':' for .NET style)
            
        Returns:
            Flattened dictionary with string values
        """
        result: Dict[str, str] = {}
        
        for key, value in data.items():
            new_key = f"{prefix}{separator}{key}" if prefix else key
            
            if isinstance(value, dict):
                result.update(self._flatten_dict(value, new_key, separator))
            else:
                result[new_key] = str(value)
        
        return result

    @staticmethod
    def get_supported_formats() -> List[str]:
        """Get list of supported file formats.
        
        Returns:
            List of supported file extensions
        """
        return ['.env', '.yml', '.yaml', '.json', '.ini', '.cfg', '.conf']


class VariableFilter:
    """Filters and processes loaded variables based on configuration."""

    def __init__(self, variables: Dict[str, str], var_info: List[VariableInfo]):
        """Initialize the filter with variables and configuration.
        
        Args:
            variables: Loaded environment variables
            var_info: Configuration for variables to display
        """
        self.variables = variables
        self.var_info = var_info

    def filter_variables(self) -> List[VariableInfo]:
        """Filter variables based on configuration.
        
        Returns:
            List of VariableInfo objects with actual values
        """
        result: List[VariableInfo] = []
        
        for info in self.var_info:
            if info.key in self.variables:
                # Update the value with the actual environment variable value
                updated_info = VariableInfo(
                    key=info.key,
                    value=self.variables[info.key],
                    display_name=info.display_name,
                    group=info.group,
                    show_value=info.show_value,
                    transform=info.transform
                )
                result.append(updated_info)
            elif info.key.startswith('*') and info.key.endswith('*'):
                # Handle wildcard patterns
                pattern = info.key[1:-1]
                matches = [
                    k for k in self.variables.keys()
                    if pattern in k
                ]
                for match in matches:
                    updated_info = VariableInfo(
                        key=match,
                        value=self.variables[match],
                        display_name=info.display_name or match,
                        group=info.group,
                        show_value=info.show_value,
                        transform=info.transform
                    )
                    result.append(updated_info)
        
        return result

    @staticmethod
    def apply_transform(value: str, transform: Optional[str]) -> str:
        """Apply transformation to a value.
        
        Args:
            value: Original value
            transform: Transformation type
            
        Returns:
            Transformed value
        """
        if not transform:
            return value
        
        if transform.lower() == 'upper':
            return value.upper()
        elif transform.lower() == 'lower':
            return value.lower()
        elif transform.lower() == 'title':
            return value.title()
        elif transform.lower() == 'hide':
            # Hide all but first and last characters
            if len(value) <= 2:
                return '*' * len(value)
            return f"{value[0]}{'*' * (len(value) - 2)}{value[-1]}"
        else:
            return value
