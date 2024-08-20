"""Default configuration values and constants."""

from typing import Dict, Any

DEFAULT_CONFIG: Dict[str, Any] = {
    "display": {
        "keys": ["*"],
        "exclude_keys": [],
        "format": "{key}={value}"
    },
    "env_file": ".env",
    "style": {
        "position": "bottom",
        "color": "dim"
    }
}

DEFAULT_ENV_FILE = ".env"
