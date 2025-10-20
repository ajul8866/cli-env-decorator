"""Environment variable loading and processing module."""

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from .config import get_config
from .exceptions import ConfigError, FileError, ValidationError
from .io import read_text_file
from .models import EnvPair, EnvVar


class EnvLoader:
    """Loads environment variables from various sources."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize the loader.

        Args:
            config_path: Path to configuration file.
        """
        self.config = get_config(config_path)

    def load_from_file(self, file_path: Union[str, Path]) -> Dict[str, str]:
        """Load environment variables from a file.

        Args:
            file_path: Path to the environment file.

        Returns:
            Dictionary of environment variables.

        Raises:
            FileError: If the file cannot be read.
            ValidationError: If the file format is invalid.
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileError(f"Environment file not found: {file_path}")

        try:
            content = read_text_file(file_path)
        except Exception as e:
            raise FileError(f"Failed to read environment file: {e}")

        env_vars = {}
        for line_num, line in enumerate(content.split('\n'), 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # Match KEY=VALUE or KEY="VALUE" format
            match = re.match(r'^([A-Za-z_][A-Za-z0-9_:]*)\s*=\s*(.*)$', line)
            if not match:
                raise ValidationError(
                    f"Invalid environment variable format at line {line_num}: {line}"
                )

            key, value = match.groups()
            # Remove quotes if present
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]

            env_vars[key] = value

        return env_vars

    def load_from_env(self) -> Dict[str, str]:
        """Load environment variables from the system environment.

        Returns:
            Dictionary of all environment variables.
        """
        return dict(os.environ)

    def load_combined(self) -> Dict[str, str]:
        """Load variables from both file and environment.

        Returns:
            Merged dictionary of environment variables.
        """
        env_vars = self.load_from_env()
        if self.config.env_file:
            file_vars = self.load_from_file(self.config.env_file)
            env_vars.update(file_vars)
        return env_vars


class EnvProcessor:
    """Processes and filters environment variables."""

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        """Initialize the processor.

        Args:
            config_path: Path to configuration file.
        """
        self.config = get_config(config_path)

    def filter_vars(
        self, env_vars: Dict[str, str], 
        include_vars: Optional[List[str]] = None,
        exclude_vars: Optional[List[str]] = None
    ) -> Dict[str, str]:
        """Filter environment variables based on configuration.

        Args:
            env_vars: Dictionary of all environment variables.
            include_vars: List of variables to include (overrides config).
            exclude_vars: List of variables to exclude (overrides config).

        Returns:
            Filtered dictionary of environment variables.

        Raises:
            ValidationError: If a variable in include_vars is not found.
        """
        include_vars = include_vars or self.config.include_vars
        exclude_vars = exclude_vars or self.config.exclude_vars

        # Start with all variables or just included ones
        if include_vars:
            filtered = {}
            for var in include_vars:
                if var not in env_vars:
                    raise ValidationError(
                        f"Environment variable not found: {var}"
                    )
                filtered[var] = env_vars[var]
        else:
            filtered = dict(env_vars)

        # Remove excluded variables
        for var in exclude_vars or []:
            filtered.pop(var, None)

        return filtered

    def group_vars(
        self, env_vars: Dict[str, str]
    ) -> Dict[str, Dict[str, str]]:
        """Group variables based on .NET-style naming conventions.

        Args:
            env_vars: Dictionary of environment variables.

        Returns:
            Dictionary of grouped variables.
        """
        grouped = {}
        ungrouped = {}

        for key, value in env_vars.items():
            if ':' in key:
                parts = key.split(':', 1)
                group = parts[0]
                name = parts[1]

                if group not in grouped:
                    grouped[group] = {}
                grouped[group][name] = value
            else:
                ungrouped[key] = value

        # Add ungrouped variables to the result
        if ungrouped:
            grouped[''] = ungrouped

        return grouped

    def process(
        self,
        env_vars: Optional[Dict[str, str]] = None,
        include_vars: Optional[List[str]] = None,
        exclude_vars: Optional[List[str]] = None
    ) -> List[EnvVar]:
        """Process environment variables into a list of EnvVar objects.

        Args:
            env_vars: Environment variables to process.
            include_vars: Variables to include.
            exclude_vars: Variables to exclude.

        Returns:
            List of processed environment variables.
        """
        if env_vars is None:
            loader = EnvLoader(self.config.config_path)
            env_vars = loader.load_combined()

        filtered = self.filter_vars(env_vars, include_vars, exclude_vars)
        grouped = self.group_vars(filtered)

        result = []
        for group_name, group_vars in grouped.items():
            for var_name, var_value in group_vars.items():
                # Create key with or without group prefix
                if group_name:
                    key = f"{group_name}:{var_name}"
                else:
                    key = var_name

                # Get display name from config or use the key
                display_name = self.config.display_names.get(key, var_name)

                result.append(EnvVar(
                    key=key,
                    value=var_value,
                    display_name=display_name,
                    group=group_name or None
                ))

        # Sort by group then by display name
        result.sort(key=lambda x: (x.group or '', x.display_name))

        return result


def load_environment_vars(
    config_path: Optional[Union[str, Path]] = None,
    include_vars: Optional[List[str]] = None,
    exclude_vars: Optional[List[str]] = None
) -> List[EnvVar]:
    """Load and process environment variables.

    Args:
        config_path: Path to configuration file.
        include_vars: Variables to include.
        exclude_vars: Variables to exclude.

    Returns:
        List of processed environment variables.

    Raises:
        ConfigError: If configuration is invalid.
        FileError: If environment file cannot be read.
        ValidationError: If variable validation fails.
    """
    processor = EnvProcessor(config_path)
    return processor.process(
        include_vars=include_vars,
        exclude_vars=exclude_vars
    )


def format_env_pairs(env_vars: List[EnvVar]) -> List[EnvPair]:
    """Format environment variables as key-value pairs for display.

    Args:
        env_vars: List of environment variables.

    Returns:
        List of formatted environment variable pairs.
    """
    return [
        EnvPair(
            key=var.display_name,
            value=var.value
        )
        for var in env_vars
    ]
