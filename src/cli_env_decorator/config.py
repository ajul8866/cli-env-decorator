"""Configuration management for CLI Environment Decorator.

This module handles loading and validating configuration from files,
allowing users to customize which environment variables are displayed
and how they are formatted in the terminal footer.
"""

import os
import json
from typing import Dict, List, Any, Optional
from pathlib import Path


class Config:
    """Manages configuration for environment variable display.
    
    Configuration can be loaded from a JSON file and includes:
    - Which environment variables to display
    - Formatting options
    - Grouping settings for .NET-style variables
    """
    
    DEFAULT_CONFIG = {
        "display_variables": [],
        "include_groups": ["ConnectionStrings", "app"],
        "format": {
            "prefix": "[ENV] ",
            "separator": " | ",
            "key_value_separator": ": "
        },
        "dotnet_style": True,
        "max_width": 100
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration with optional custom config file path.
        
        Args:
            config_path: Path to configuration file. If None, looks for
                        .env-decorator.json in current directory and home.
        """
        self._config = self.DEFAULT_CONFIG.copy()
        self._config_path = config_path
        
        if config_path:
            self._load_config_from_file(config_path)
        else:
            self._find_and_load_config()
    
    def _find_and_load_config(self) -> None:
        """Find and load configuration file from default locations."""
        # Check current directory
        current_dir_config = Path.cwd() / ".env-decorator.json"
        if current_dir_config.exists():
            self._load_config_from_file(str(current_dir_config))
            return
        
        # Check home directory
        home_config = Path.home() / ".env-decorator.json"
        if home_config.exists():
            self._load_config_from_file(str(home_config))
    
    def _load_config_from_file(self, config_path: str) -> None:
        """Load configuration from a JSON file.
        
        Args:
            config_path: Path to the configuration file
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is not valid JSON
            ValueError: If config contains invalid values
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                user_config = json.load(f)
            
            # Validate configuration
            self._validate_config(user_config)
            
            # Merge with defaults
            self._merge_config(user_config)
            self._config_path = config_path
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Invalid JSON in configuration file {config_path}",
                e.doc,
                e.pos
            )
    
    def _validate_config(self, config: Dict[str, Any]) -> None:
        """Validate configuration values.
        
        Args:
            config: Configuration dictionary to validate
            
        Raises:
            ValueError: If configuration contains invalid values
        """
        # Validate display_variables
        if "display_variables" in config:
            if not isinstance(config["display_variables"], list):
                raise ValueError("display_variables must be a list")
            if not all(isinstance(item, str) for item in config["display_variables"]):
                raise ValueError("All display_variables items must be strings")
        
        # Validate include_groups
        if "include_groups" in config:
            if not isinstance(config["include_groups"], list):
                raise ValueError("include_groups must be a list")
            if not all(isinstance(item, str) for item in config["include_groups"]):
                raise ValueError("All include_groups items must be strings")
        
        # Validate format section
        if "format" in config:
            if not isinstance(config["format"], dict):
                raise ValueError("format must be a dictionary")
            
            format_keys = ["prefix", "separator", "key_value_separator"]
            for key in format_keys:
                if key in config["format"] and not isinstance(config["format"][key], str):
                    raise ValueError(f"format.{key} must be a string")
        
        # Validate dotnet_style
        if "dotnet_style" in config and not isinstance(config["dotnet_style"], bool):
            raise ValueError("dotnet_style must be a boolean")
        
        # Validate max_width
        if "max_width" in config:
            if not isinstance(config["max_width"], int) or config["max_width"] <= 0:
                raise ValueError("max_width must be a positive integer")
    
    def _merge_config(self, user_config: Dict[str, Any]) -> None:
        """Merge user configuration with defaults.
        
        Args:
            user_config: User-provided configuration dictionary
        """
        # Recursively merge dictionaries
        for key, value in user_config.items():
            if key in self._config and isinstance(self._config[key], dict) and isinstance(value, dict):
                self._config[key].update(value)
            else:
                self._config[key] = value
    
    @property
    def display_variables(self) -> List[str]:
        """Get list of variables to explicitly display."""
        return self._config.get("display_variables", [])
    
    @property
    def include_groups(self) -> List[str]:
        """Get list of groups to include (for .NET-style variables)."""
        return self._config.get("include_groups", [])
    
    @property
    def format_prefix(self) -> str:
        """Get format prefix string."""
        return self._config.get("format", {}).get("prefix", "")
    
    @property
    def format_separator(self) -> str:
        """Get format separator string."""
        return self._config.get("format", {}).get("separator", " ")
    
    @property
    def format_key_value_separator(self) -> str:
        """Get key-value separator string."""
        return self._config.get("format", {}).get("key_value_separator", "=")
    
    @property
    def dotnet_style(self) -> bool:
        """Get whether .NET-style grouping is enabled."""
        return self._config.get("dotnet_style", True)
    
    @property
    def max_width(self) -> int:
        """Get maximum width for displayed content."""
        return self._config.get("max_width", 100)
    
    def save_config(self, config_path: Optional[str] = None) -> None:
        """Save current configuration to file.
        
        Args:
            config_path: Path to save configuration. If None, uses
                        current config path or creates new one in current directory.
        """
        save_path = config_path or self._config_path or ".env-decorator.json"
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2)
        except Exception as e:
            raise IOError(f"Failed to save configuration to {save_path}: {str(e)}")
    
    def get_variable_config(self, variable_name: str) -> Dict[str, Any]:
        """Get configuration for a specific variable.
        
        Args:
            variable_name: Name of the environment variable
            
        Returns:
            Dictionary containing variable-specific configuration
        """
        # Check if variable is explicitly configured
        for var_config in self.display_variables:
            if isinstance(var_config, dict) and variable_name in var_config:
                return var_config[variable_name]
        
        # Check if variable matches any group
        if self.dotnet_style:
            for group in self.include_groups:
                if variable_name.startswith(f"{group}__") or ":" in variable_name:
                    return {"display": True, "group": group}
        
        return {"display": False}
    
    def should_display_variable(self, variable_name: str) -> bool:
        """Check if a variable should be displayed based on configuration.
        
        Args:
            variable_name: Name of the environment variable
            
        Returns:
            True if variable should be displayed, False otherwise
        """
        # Check explicit display list
        if variable_name in self.display_variables:
            return True
        
        # Check .NET-style groups
        if self.dotnet_style:
            for group in self.include_groups:
                if variable_name.startswith(f"{group}__") or ":" in variable_name:
                    return True
        
        return False
