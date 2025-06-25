"""Environment variable loader."""

import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Union

from .environment import get_env_vars, load_env_file
from .exceptions import EnvFileNotFoundError, InvalidEnvFileError, ValidationError


class EnvLoader:
    """Handles loading and filtering of environment variables."""
    
    def __init__(self, env_file: Optional[Union[str, Path]] = None):
        """Initialize the loader.
        
        Args:
            env_file: Optional path to environment file
        """
        self.env_file = Path(env_file) if env_file else None
        self._validate_env_file()
    
    def _validate_env_file(self) -> None:
        """Validate the environment file path."""
        if self.env_file is None:
            return
        
        # Convert to absolute path
        if not self.env_file.is_absolute():
            self.env_file = Path.cwd() / self.env_file
        
        # Check if file exists
        if not self.env_file.exists():
            raise EnvFileNotFoundError(f"Environment file not found: {self.env_file}")
        
        # Check if file is readable
        if not os.access(self.env_file, os.R_OK):
            raise ValidationError(f"Environment file is not readable: {self.env_file}")
    
    def load(
        self,
        keys: Optional[List[str]] = None,
        group_filter: Optional[str] = None,
        debug: bool = False
    ) -> Dict[str, str]:
        """Load environment variables with optional filtering.
        
        Args:
            keys: Optional list of specific keys to load
            group_filter: Optional group filter (e.g., "ConnectionStrings")
            debug: If True, returns all variables without filtering
            
        Returns:
            Dictionary of environment variables
            
        Raises:
            ValidationError: If invalid arguments are provided
        """
        # Validate arguments
        if keys is not None and not isinstance(keys, list):
            raise ValidationError("Keys must be a list of strings")
        
        if keys and not all(isinstance(k, str) for k in keys):
            raise ValidationError("All keys must be strings")
        
        if group_filter is not None and not isinstance(group_filter, str):
            raise ValidationError("Group filter must be a string")
        
        if not isinstance(debug, bool):
            raise ValidationError("Debug must be a boolean")
        
        # In debug mode, we want all variables
        if debug:
            all_vars: Dict[str, str] = {}
            if self.env_file:
                try:
                    all_vars = load_env_file(self.env_file)
                except (EnvFileNotFoundError, InvalidEnvFileError):
                    # In debug mode, continue with system vars if file fails
                    pass
            # Always include system vars in debug mode
            all_vars.update({k: v for k, v in os.environ.items() if k not in all_vars})
            return all_vars
        
        # Normal loading with filtering
        return get_env_vars(self.env_file, keys, group_filter)
    
    def get_all(self) -> Dict[str, str]:
        """Get all environment variables (system + file).
        
        Returns:
            Dictionary of all environment variables
        """
        all_vars: Dict[str, str] = {}
        
        # Load system environment first
        all_vars.update(os.environ)
        
        # Override with file variables if file exists
        if self.env_file and self.env_file.exists():
            try:
                file_vars = load_env_file(self.env_file)
                all_vars.update(file_vars)
            except (EnvFileNotFoundError, InvalidEnvFileError) as e:
                # In case of error, just return system vars
                pass
        
        return all_vars
    
    def list_keys(self) -> Set[str]:
        """List all available environment variable keys.
        
        Returns:
            Set of all environment variable keys
        """
        all_vars = self.get_all()
        return set(all_vars.keys())
    
    def search_keys(self, pattern: str) -> Set[str]:
        """Search for keys matching a pattern.
        
        Args:
            pattern: Search pattern (supports wildcards)
            
        Returns:
            Set of matching keys
        """
        import fnmatch
        
        all_keys = self.list_keys()
        pattern = pattern.lower()
        
        matches = set()
        for key in all_keys:
            if fnmatch.fnmatch(key.lower(), pattern):
                matches.add(key)
        
        return matches
    
    def has_key(self, key: str) -> bool:
        """Check if a specific environment variable exists.
        
        Args:
            key: Environment variable key
            
        Returns:
            True if key exists, False otherwise
        """
        return key in self.get_all()
    
    def reload(self) -> None:
        """Reload the environment file validation."""
        if self.env_file:
            self._validate_env_file()
