"""Data models for CLI environment decorator."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class EnvVar:
    """Represents an environment variable with metadata."""
    key: str
    value: str
    display_name: str
    group: Optional[str] = None

    @property
    def is_sensitive(self) -> bool:
        """Check if this is a sensitive variable."""
        sensitive_keys = [
            'password', 'secret', 'key', 'token',
            'credential', 'auth'
        ]
        key_lower = self.key.lower()
        return any(s in key_lower for s in sensitive_keys)

    @property
    def safe_value(self) -> str:
        """Get a safe value for display."""
        if not self.is_sensitive:
            return self.value
        # Return masked version for sensitive values
        if len(self.value) <= 4:
            return '*' * len(self.value)
        return self.value[:2] + '*' * (len(self.value) - 4) + self.value[-2:]


@dataclass
class EnvPair:
    """Represents a key-value pair for display."""
    key: str
    value: str

    def __str__(self) -> str:
        """String representation of the pair."""
        return f"{self.key}: {self.value}"


@dataclass
class StyleConfig:
    """Configuration for styling the decorator."""
    prefix: str = ""
    suffix: str = ""
    separator: str = " | "
    key_color: Optional[str] = None
    value_color: Optional[str] = None
    border_color: Optional[str] = None
    padding: int = 1


@dataclass
class GroupConfig:
    """Configuration for grouping variables."""
    enabled: bool = False
    separator: str = ":"
    group_title_format: str = "[{group}]"
