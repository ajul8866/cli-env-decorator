"""Default configuration values for the CLI Environment Decorator.

This module provides the default settings used throughout the application.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

# Default filenames
DEFAULT_CONFIG_FILE: Final = ".cli_env_decorator.yaml"
DEFAULT_ENV_FILE: Final = ".env"

# Default configuration values
DEFAULT_CONFIG: Final[dict] = {
    "env_file": DEFAULT_ENV_FILE,
    "display_keys": ["*"],
    "display_format": "{key}: {value}",
    "separator": " | ",
    "position": "bottom",
    "color": "cyan",
    "style": "bold",
    "group": {
        "connectionstrings": {
            "prefix": "ConnectionStrings:",
            "color": "green",
            "style": "bold",
        },
        "appsettings": {
            "prefix": "AppSettings:",
            "color": "yellow",
            "style": "italic",
        },
    },
}

# Special keys to exclude from display
EXCLUDED_KEYS: Final[set] = {
    "PASSWORD",
    "SECRET",
    "TOKEN",
    "API_KEY",
    "PRIVATE_KEY",
    "DATABASE_PASSWORD",
}
