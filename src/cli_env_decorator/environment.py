import os
from typing import Dict, Any, Optional

from .exceptions import EnvironmentError
from .config import Config
from .loader import EnvLoader
from .io import IOManager


class Environment:
    """Manages environment variables retrieval and processing."""

    def __init__(self, config: Config, io_manager: IOManager):
        self.config = config
        self.io_manager = io_manager
        self.loader = EnvLoader(config.source_file)

    def get_all_variables(self) -> Dict[str, Any]:
        """Retrieve all environment variables from the source file.
        
        Returns:
            A dictionary containing all environment variables.
            
        Raises:
            EnvironmentError: If variables cannot be loaded.
        """
        try:
            env_vars = self.loader.load()
            if not env_vars:
                self.io_manager.print_warning("No environment variables loaded.")
            return env_vars
        except Exception as e:
            raise EnvironmentError(f"Failed to load environment variables: {e}")

    def get_variable(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a single environment variable safely.
        
        Args:
            key: The variable name (supports dot notation for nested keys).
            default: Default value if key is not found.
            
        Returns:
            The variable value or default.
            
        Raises:
            EnvironmentError: If there's an error accessing the variable.
        """
        try:
            all_vars = self.get_all_variables()
            keys = key.split(":") if ":" in key else key.split(".")
            
            value = all_vars
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return str(value)
        except Exception as e:
            raise EnvironmentError(f"Failed to get variable '{key}': {e}")

    def get_filtered_variables(self) -> Dict[str, str]:
        """Get only the environment variables specified in the config.
        
        Returns:
            A dictionary of filtered environment variables.
        """
        all_vars = self.get_all_variables()
        filtered_vars = {}
        
        for key in self.config.variables:
            try:
                value = self.get_variable(key)
                if value is not None:
                    filtered_vars[key] = value
            except EnvironmentError:
                self.io_manager.print_warning(f"Skipping variable '{key}' due to error")
                continue
        
        return filtered_vars
