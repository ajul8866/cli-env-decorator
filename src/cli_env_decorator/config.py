"""Configuration management for cli-env-decorator."""

import os
from typing import Any, Dict, List, Optional, Tuple


class DisplayConfig:
    """Manages the display configuration from a config file."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the display configuration.
        
        Args:
            config: A dictionary with display configuration.
        """
        self.config = config or {}
        self.variable_names = self.config.get('display_variables', [])
        self.groupings = self.config.get('variable_groupings', {})

    def get_variables_to_display(self) -> List[str]:
        """
        Get the list of environment variable names to display.
        
        Returns:
            A list of variable names.
        """
        return list(self.variable_names)

    def get_grouped_variables(self) -> Dict[str, str]:
        """
        Get the grouped variables configuration.
        
        Returns:
            A dictionary mapping group names to variables.
        """
        return dict(self.groupings)


class ConfigParser:
    """Parses configuration files for cli-env-decorator."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the configuration parser.
        
        Args:
            config_path: Path to the configuration file.
        """
        self.config_path = config_path or os.path.join(os.getcwd(), '.env-decorator.json')

    def load_config(self) -> DisplayConfig:
        """
        Load configuration from the config file.
        
        Returns:
            A DisplayConfig instance.
            
        Raises:
            FileNotFoundError: If the config file doesn't exist.
            ValueError: If the config file is malformed.
        """
        if not os.path.exists(self.config_path):
            # Create a default config file
            self.create_default_config()
            return DisplayConfig()

        try:
            import json
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            return DisplayConfig(config)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file {self.config_path}: {e}")
        except Exception as e:
            raise ValueError(f"Error reading config file {self.config_path}: {e}")

    def create_default_config(self) -> None:
        """
        Create a default configuration file.
        
        Returns:
            None
        """
        default_config = {
            "display_variables": [],
            "variable_groupings": {
                "ConnectionStrings": "ConnectionStrings"
            },
            "style": {
                "border_color": "blue",
                "text_color": "white"
            }
        }

        try:
            import json
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
        except Exception as e:
            raise ValueError(f"Error creating default config file {self.config_path}: {e}")
