from typing import Dict, Any


class Environment:
    def __init__(self, env_vars: Dict[str, str]):
        self._env_vars = env_vars
        self._groups: Dict[str, Dict[str, str]] = {}
        self._group_variables()

    def _group_variables(self):
        """Group environment variables by prefix (e.g., 'ConnectionStrings:')"""
        for key, value in self._env_vars.items():
            if ':' in key:
                group, var_name = key.split(':', 1)
                if group not in self._groups:
                    self._groups[group] = {}
                self._groups[group][var_name] = value

    def get_variable(self, key: str) -> str:
        """Get a single environment variable"""
        return self._env_vars.get(key, '')

    def get_group(self, group_name: str) -> Dict[str, str]:
        """Get all variables in a specific group"""
        return self._groups.get(group_name, {})

    def get_all_variables(self) -> Dict[str, str]:
        """Get all environment variables"""
        return self._env_vars.copy()

    def get_display_items(self, config: Any) -> Dict[str, str]:
        """Get variables to display based on configuration"""
        items = {}
        
        if hasattr(config, 'groups') and config.groups:
            for group in config.groups:
                group_vars = self.get_group(group)
                for var_name, value in group_vars.items():
                    items[f"{group}:{var_name}"] = value
        
        if hasattr(config, 'variables') and config.variables:
            for var in config.variables:
                if ':' not in var:
                    value = self.get_variable(var)
                    if value:
                        items[var] = value
        
        return items
