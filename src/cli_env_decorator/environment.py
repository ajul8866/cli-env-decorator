"""Environment variable management and abstraction."""

import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Any

from .config import Config, DisplayRule


class EnvironmentManager:
    """Manages loading and filtering of environment variables."""

    def __init__(self, config: Config):
        """Initialize the environment manager.

        Args:
            config: The application configuration.
        """
        self._config = config
        self._env_vars: Dict[str, str] = {}

    def load_variables(self, env_file: Optional[Path] = None) -> None:
        """Load variables from file and current process environment.

        Args:
            env_file: Optional path to a .env file.
        """
        self._env_vars.clear()
        self._env_vars.update(dict(os.environ))

        if env_file and env_file.exists():
            try:
                with open(env_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            self._env_vars[key.strip()] = value.strip()
            except (IOError, OSError) as e:
                # Log or handle file read error silently for now
                pass

    def get_display_variables(self) -> Dict[str, str]:
        """Get variables filtered and prepared for display."""
        if not self._config.display_rules:
            return {}

        display_vars: Dict[str, str] = {}
        all_keys = set(self._env_vars.keys())

        # Collect keys from all rules
        keys_to_show: Set[str] = set()
        for rule in self._config.display_rules:
            matched_keys = self._match_rule(rule, all_keys)
            keys_to_show.update(matched_keys)

        for key in sorted(list(keys_to_show)):
            value = self._env_vars.get(key)
            if value is not None:
                display_vars[key] = value

        return display_vars

    def _match_rule(self, rule: DisplayRule, all_keys: Set[str]) -> Set[str]:
        """Match a rule against available environment keys.

        Args:
            rule: The display rule to apply.
            all_keys: A set of all available environment variable keys.

        Returns:
            A set of keys that match the rule.
        """
        matched_keys: Set[str] = set()
        
        for key in all_keys:
            # .NET style matching (e.g., ConnectionStrings__DefaultConnection)
            # Supports both ':' and '__' separators in rules
            # But only checks for '__' in actual env var keys
            rule_key = rule.key.replace(':', '__')
            if '*' in rule_key:
                prefix = rule_key.split('*')[0]
                if key.startswith(prefix):
                    matched_keys.add(key)
            elif key == rule_key:
                matched_keys.add(key)
        
        return matched_keys

    def _is_included(self, key: str) -> bool:
        """Check if a key should be included based on include patterns.

        Args:
            key: The environment variable key.

        Returns:
            True if the key should be included, False otherwise.
        """
        # If no include patterns, include everything not excluded
        if not self._config.include_keys:
            return not self._is_excluded(key)
        
        # Check against include patterns
        for pattern in self._config.include_keys:
            if self._match_pattern(key, pattern):
                return not self._is_excluded(key)
        return False

    def _is_excluded(self, key: str) -> bool:
        """Check if a key should be excluded based on exclude patterns.

        Args:
            key: The environment variable key.

        Returns:
            True if the key should be excluded, False otherwise.
        """
        for pattern in self._config.exclude_keys:
            if self._match_pattern(key, pattern):
                return True
        return False

    def _match_pattern(self, key: str, pattern: str) -> bool:
        """Check if a key matches a pattern.

        Args:
            key: The environment variable key.
            pattern: The pattern to match against.

        Returns:
            True if the key matches the pattern, False otherwise.
        """
        if '*' in pattern:
            prefix = pattern.split('*')[0]
            return key.startswith(prefix)
        return key == pattern
