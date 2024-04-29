from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import os
import json
from pathlib import Path


@dataclass
class DecoratorConfig:
    """Configuration for the CLI environment decorator."""
    
    # Which variables to display
    display_vars: List[str] = field(default_factory=lambda: ["DATABASE_URL", "API_KEY"])
    
    # Custom aliases for variables (e.g., {"DATABASE_URL": "DB"})
    aliases: Dict[str, str] = field(default_factory=dict)
    
    # Custom format strings
    format: str = "{key}: {value}"
    
    # Colors (for terminal support)
    colors: Dict[str, str] = field(default_factory=lambda: {
        "key": "cyan",
        "value": "green"
    })
    
    # Environment file to load from
    env_file: str = ".env"

    @classmethod
    def from_file(cls, config_path: str = ".cli_decorator.json") -> 'DecoratorConfig':
        """Load configuration from a JSON file.
        
        Args:
            config_path: Path to the configuration file
            
        Returns:
            DecoratorConfig instance
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
        """
        path = Path(config_path)
        if not path.exists():
            # Create default config if it doesn't exist
            default_config = cls()
            default_config.save_to_file(config_path)
            return default_config
            
        with open(path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                return cls(**data)
            except json.JSONDecodeError as e:
                raise json.JSONDecodeError(f"Invalid JSON in {config_path}", e.doc, e.pos)
    
    def save_to_file(self, config_path: str) -> None:
        """Save configuration to a JSON file.
        
        Args:
            config_path: Path to save the configuration
        """
        path = Path(config_path)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.__dict__, f, indent=2)
