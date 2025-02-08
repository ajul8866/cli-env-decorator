from typing import Dict, Any, Optional, List
from pathlib import Path
import os
import logging
from .exceptions import EnvFileError, ConfigurationError
from .loader import load_env_file
from .config import get_config

logger = logging.getLogger(__name__)


class EnvironmentManager:
    """Manages environment variable loading and caching."""
    
    def __init__(self, env_file: Optional[str] = None):
        self._env_file = env_file
        self._config = get_config()
        self._cache: Dict[str, Any] = {}
        self._last_mtime: Optional[float] = None
        
    @property
    def env_file_path(self) -> Optional[Path]:
        """Get the path to the environment file."""
        if self._env_file:
            return Path(self._env_file)
        
        # Try to find .env in current directory
        current_dir = Path.cwd()
        env_path = current_dir / '.env'
        if env_path.exists():
            return env_path
            
        return None
    
    def _is_cache_valid(self) -> bool:
        """Check if the cache is still valid based on file modification time."""
        if not self.env_file_path or not self._cache:
            return False
            
        try:
            current_mtime = self.env_file_path.stat().st_mtime
            return self._last_mtime == current_mtime
        except OSError:
            return False
    
    def load_variables(self) -> Dict[str, str]:
        """Load environment variables from file and system."""
        # Return cached data if valid
        if self._is_cache_valid():
            logger.debug("Using cached environment variables")
            return self._cache.copy()
        
        # Start with system environment variables
        env_vars = dict(os.environ)
        
        # Load from file if exists
        if self.env_file_path:
            try:
                file_vars = load_env_file(self.env_file_path)
                env_vars.update(file_vars)
                
                # Update cache info
                self._cache = env_vars.copy()
                self._last_mtime = self.env_file_path.stat().st_mtime
                
            except EnvFileError as e:
                logger.warning(f"Could not load env file: {e}")
                # Continue with system variables only
        
        return env_vars
    
    def get_display_variables(self) -> Dict[str, str]:
        """Get variables that should be displayed based on configuration."""
        env_vars = self.load_variables()
        display_vars = {}
        
        # Get display configuration
        display_config = self._config.get('display', {})
        show_all = display_config.get('show_all', False)
        selected_keys = display_config.get('selected_keys', [])
        hidden_keys = display_config.get('hidden_keys', [])
        
        if show_all:
            # Show all variables except hidden ones
            for key, value in env_vars.items():
                if key not in hidden_keys:
                    display_vars[key] = value
        else:
            # Show only selected keys
            for key in selected_keys:
                if key in env_vars and key not in hidden_keys:
                    display_vars[key] = env_vars[key]
        
        return display_vars
    
    def get_grouped_variables(self) -> Dict[str, Dict[str, str]]:
        """Get variables grouped by prefix (e.g., for .NET connection strings)."""
        display_vars = self.get_display_variables()
        grouped: Dict[str, Dict[str, str]] = {}
        
        grouping_config = self._config.get('grouping', {})
        enabled = grouping_config.get('enabled', False)
        separator = grouping_config.get('separator', ':')
        
        if not enabled:
            return {'default': display_vars}
        
        for key, value in display_vars.items():
            if separator in key:
                group, subkey = key.split(separator, 1)
                if group not in grouped:
                    grouped[group] = {}
                grouped[group][subkey] = value
            else:
                if 'default' not in grouped:
                    grouped['default'] = {}
                grouped['default'][key] = value
        
        return grouped
    
    def validate_required_variables(self) -> List[str]:
        """Check if all required variables are present."""
        required = self._config.get('required_variables', [])
        env_vars = self.load_variables()
        
        missing = []
        for var in required:
            if var not in env_vars:
                missing.append(var)
        
        return missing
    
    def refresh(self) -> None:
        """Force refresh of environment variables."""
        self._cache.clear()
        self._last_mtime = None
        logger.debug("Environment cache cleared")


# Global environment manager instance
_env_manager: Optional[EnvironmentManager] = None


def get_env_manager(env_file: Optional[str] = None) -> EnvironmentManager:
    """Get or create the global environment manager instance."""
    global _env_manager
    if _env_manager is None or env_file is not None:
        _env_manager = EnvironmentManager(env_file)
    return _env_manager


def get_environment_variables(env_file: Optional[str] = None) -> Dict[str, str]:
    """Convenience function to get all environment variables."""
    return get_env_manager(env_file).load_variables()


def get_display_variables() -> Dict[str, str]:
    """Convenience function to get variables for display."""
    return get_env_manager().get_display_variables()


def refresh_environment() -> None:
    """Convenience function to refresh environment variables."""
    get_env_manager().refresh()
