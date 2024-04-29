import os
from pathlib import Path
from typing import Dict, Any


class EnvLoader:
    """Loads environment variables from a specified file."""

    def __init__(self, source_file: str = ".env"):
        """Initialize the loader with a source file.
        
        Args:
            source_file: Path to the environment file (default: .env)
        """
        self.source_file = Path(source_file)

    def load(self) -> Dict[str, Any]:
        """Load variables from the source file.
        
        Returns:
            Dictionary of environment variables
            
        Raises:
            FileNotFoundError: If source file doesn't exist
        """
        if not self.source_file.exists():
            raise FileNotFoundError(f"Environment file not found: {self.source_file}")
            
        env_vars = {}
        with open(self.source_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue
                    
                # Parse key=value pairs
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"\'')
                    env_vars[key] = value
                    
        return env_vars

    def get_nested_value(self, data: Dict[str, Any], key: str) -> str:
        """Get nested value from environment variables, supporting .NET-style grouping.
        
        Args:
            data: Dictionary of environment variables
            key: Key to retrieve (supports dot notation like 'ConnectionStrings:DefaultConnection')
            
        Returns:
            The value associated with the key
            
        Raises:
            KeyError: If the key is not found
        """
        # Handle .NET-style grouping (e.g., 'ConnectionStrings:DefaultConnection')
        if ':' in key:
            prefix, suffix = key.split(':', 1)
            # Look for variables with the prefix (e.g., 'ConnectionStrings__DefaultConnection')
            full_key = f"{prefix}__{suffix}"
            if full_key in data:
                return data[full_key]
        
        # Fallback to direct key lookup
        if key not in data:
            raise KeyError(f"Environment variable '{key}' not found")
            
        return data[key]
